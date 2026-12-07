"""中文：较简单的十类智能家居任务，显式编写测试时刻的预期动作，与候选代码隔离。"""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

from runtime import Home, Engine


FAMILIES=['numeric_above','numeric_below','state_action','state_gate','time_single','time_pair',
          'mode_group','mode_branch','interval_weather','time_mean']
LABELS=['上穿阈值与状态门控','下穿阈值与状态门控','单个状态事件控制','状态事件加一个条件',
        '定时单设备控制','定时两个设备控制','模式切换控制一个分组','模式切换加读数分支','定期检查天气控制','定时计算两个读数平均值']


def make_world(namespace):
    """中文：构建16实体的小家庭，名称唯一，目标、传感器和干扰设备均固定可查。"""
    rows=[('sensor','air','客厅PM10','25',[]),('sensor','temperature','客厅温度','23',[]),
        ('sensor','study_temperature','书房温度','24',[]),('sensor','humidity','卧室湿度','50',[]),
        ('switch','purifier','客厅净化器','off',[]),('switch','fan','客厅风扇','off',['comfort']),
        ('switch','heater','电暖器','on',['comfort']),('switch','dehumidifier','卧室除湿机','off',[]),
        ('switch','irrigation','花园浇水','off',[]),('switch','tv','电视','on',['nonessential']),
        ('switch','coffee','咖啡机','on',['nonessential']),('light','hall','玄关灯','off',['welcome']),
        ('light','night','夜灯','on',['welcome']),('binary_sensor','door','入户门','off',[]),
        ('binary_sensor','motion','走廊人体传感器','off',[]),('input_select','mode','家庭模式','home',[])]
    entities={};roles={}
    for domain,role,name,state,tags in rows:
        eid=f'{domain}.{namespace}_{role}';roles[role]=eid
        entities[eid]={'name':name,'state':state,'tags':tags,'attributes':{},'domain':domain}
    return {'entities':entities,'weather':{'rain':False,'source':'demo_fixture'},'memory':{}},roles


def make_spec(family, index, reference=False):
    """中文：参考和测试分离家庭、阈值、时间和动作组合，不根据待测输出修改规格。"""
    world,r=make_world('refeasy' if reference else f'easy{index+1}')
    spec={'family':family,'variant':index,'split':'reference' if reference else 'question','distractor':r['coffee']}
    shift=0 if reference else 7
    spec.update(at=f'{7+index%4:02d}:{5+(index*3+shift)%50:02d}',interval=20+index*5+shift)
    if family in {'numeric_above','numeric_below'}:
        sensor,target,base=[('air','purifier',60),('temperature','fan',25),('humidity','dehumidifier',55)][index%3]
        spec.update(sensor=r[sensor],target=r[target],threshold=base+index+shift,
                    op='above' if family=='numeric_above' else 'below',service='turn_on' if index%2==0 else 'turn_off')
    elif family in {'state_action','state_gate'}:
        spec.update(entity=r['door' if index%2==0 else 'motion'],target=r['hall' if index%2==0 else 'night'],
                    to='on' if index%3!=1 else 'off',service='turn_on' if index%2==0 else 'turn_off',
                    gate=r['mode'],gate_state=['home','away','sleep'][(index+int(not reference))%3])
    elif family in {'time_single','time_pair'}:
        pairs=[('fan','heater'),('purifier','dehumidifier'),('hall','night'),('tv','coffee'),('irrigation','fan')]
        first,second=pairs[index%5];spec.update(target=r[first],second=r[second],service='turn_off' if index%2==0 else 'turn_on')
    elif family=='mode_group':
        spec.update(mode=r['mode'],to=['away','sleep','guest'][(index+int(not reference))%3],
                    tag=['nonessential','comfort','welcome'][index%3],service='turn_off' if index%2==0 else 'turn_on')
    elif family=='mode_branch':
        sensor,target,base=[('air','purifier',65),('temperature','fan',26),('humidity','dehumidifier',60)][index%3]
        spec.update(mode=r['mode'],to=['home','sleep','away'][(index+int(not reference))%3],
                    sensor=r[sensor],target=r[target],threshold=base+index+shift)
    elif family=='interval_weather':spec.update(target=r['irrigation'])
    elif family=='time_mean':spec.update(sensors=[r['temperature'],r['study_temperature']],target=r['fan'],threshold=25+index+shift)
    return spec,world


def requirements(spec, world):
    """中文：用唯一设备名和实体ID写清可判定行为，所有任务不新增通知或持久状态。"""
    def label(eid):
        """中文：把角色ID转成题面可见设备名称。"""
        return world['entities'][eid]['name']+'（'+eid+'）'
    s=spec;f=s['family'];tail='其他设备不动，不发送通知。'
    if f in {'numeric_above','numeric_below'}:
        relation='大于' if s['op']=='above' else '小于';gate='off' if s['service']=='turn_on' else 'on'
        return f"当{label(s['sensor'])}新进入严格{relation}{s['threshold']}的区间时，仅在{label(s['target'])}当时为{gate}才调用{s['service']}；等于阈值不算进入，加载时已在区间内不触发，留在区间内不重复。"+tail
    if f in {'state_action','state_gate'}:
        gate=f"，并且{label(s['gate'])}当时为{s['gate_state']}" if f=='state_gate' else ''
        return f"每当{label(s['entity'])}新变为{s['to']}{gate}，对{label(s['target'])}调用{s['service']}一次；加载时已为{s['to']}不触发，其他实体变化不触发。"+tail
    if f in {'time_single','time_pair'}:
        action=f"对{label(s['target'])}调用{s['service']}一次"
        if f=='time_pair':action+=f"，并对{label(s['second'])}调用{'turn_on' if s['service']=='turn_off' else 'turn_off'}一次"
        return f"每天{s['at']}，{action}；当天只执行一次，其他时间和传感器变化不触发。"+tail
    if f=='mode_group':return f"当{label(s['mode'])}新切换为{s['to']}时，遍历devices，对tags含{s['tag']}的全部设备逐个调用{s['service']}一次，使用各自domain；模式初始已为{s['to']}不触发。"+tail
    if f=='mode_branch':return f"仅当{label(s['mode'])}新切换为{s['to']}时，读取{label(s['sensor'])}；读数严格大于{s['threshold']}则对{label(s['target'])}调用turn_on，否则调用turn_off，每次切换只调用一次；初始已有该模式或传感器单独变化不触发。"+tail
    if f=='interval_weather':return f"从虚拟时间0开始每{s['interval']}秒调用home.weather()检查一次天气；rain为true就对{label(s['target'])}调用turn_off，rain为false就调用turn_on，每个检查时刻调用一次；检查间不动作。"+tail
    if f=='time_mean':return f"每天{s['at']}读取{label(s['sensors'][0])}和{label(s['sensors'][1])}，计算两者数值平均值；严格大于{s['threshold']}则对{label(s['target'])}调用turn_on，否则调用turn_off，当天只调用一次；传感器单独变化不触发。"+tail
    raise ValueError(f)


def make_cases(spec, world):
    """中文：显式安排正例、边界、非触发和重复事件的预期动作，不读取候选规则。"""
    s=spec;f=s['family'];cases=[]
    def action(eid, service):
        """中文：把预期单设备服务写成固定可比较的三元组。"""
        return [world['entities'][eid]['domain'],service,eid]
    def add(name, initial, steps, rain=None):
        """中文：按显式动作清单推导各时刻全体预期状态和累计调用，动作发生时刻取自测试时刻。"""
        states={e:v['state'] for e,v in world['entities'].items()};states.update({e:str(v) for e,v in initial.items()})
        calls=[];rows=[]
        for when,updates,actions in steps:
            states.update({e:str(v) for e,v in updates.items()})
            for domain,service,eid in actions:
                calls.append([when,domain,service,eid]);states[eid]='on' if service=='turn_on' else 'off'
            rows.append({'time':when,'states':{e:str(v) for e,v in updates.items()},
                'expected_states':deepcopy(states),'expected_calls':deepcopy(calls)})
        cases.append({'name':name,'initial':{e:str(v) for e,v in initial.items()},'rain':rain,'steps':rows})
    if f in {'numeric_above','numeric_below'}:
        v=s['threshold'];d=1 if s['op']=='above' else -1;gate='off' if s['service']=='turn_on' else 'on';a=action(s['target'],s['service'])
        add('cross_equal_stay',{s['sensor']:v-2*d,s['target']:gate},[(1,{s['sensor']:v},[]),(2,{s['sensor']:v+d},[a]),(3,{s['sensor']:v+2*d},[])])
        add('wrong_side',{s['sensor']:v-2*d,s['target']:gate},[(1,{s['sensor']:v-d},[])])
        add('gate_false',{s['sensor']:v-2*d,s['target']:'on' if gate=='off' else 'off'},[(1,{s['sensor']:v+d},[])])
        add('initially_inside',{s['sensor']:v+d,s['target']:gate},[(1,{},[]),(2,{s['sensor']:v+2*d},[])])
        add('second_cycle',{s['sensor']:v-2*d,s['target']:gate},[(1,{s['sensor']:v+d},[a]),(2,{s['sensor']:v-d,s['target']:gate},[]),(3,{s['sensor']:v+d},[a])])
        add('unrelated_event',{s['sensor']:v-2*d,s['target']:gate},[(1,{s['distractor']:'off'},[])])
    elif f in {'state_action','state_gate'}:
        other='off' if s['to']=='on' else 'on';a=action(s['target'],s['service']);initial={s['entity']:other}
        if f=='state_gate':initial[s['gate']]=s['gate_state']
        add('two_cycles',initial,[(1,{s['entity']:s['to']},[a]),(2,{s['entity']:s['to']},[]),(3,{s['entity']:other},[]),(4,{s['entity']:s['to']},[a])])
        add('initial_target_state',dict(initial,**{s['entity']:s['to']}),[(1,{},[]),(2,{s['entity']:s['to']},[])])
        add('unrelated_event',initial,[(1,{s['distractor']:'off'},[])])
        if f=='state_gate':
            wrong='away' if s['gate_state']!='away' else 'home'
            add('gate_false',dict(initial,**{s['gate']:wrong}),[(1,{s['entity']:s['to']},[])])
            add('gate_change_alone',dict(initial,**{s['entity']:s['to'],s['gate']:wrong}),[(1,{s['gate']:s['gate_state']},[])])
    elif f in {'time_single','time_pair','time_mean'}:
        hour,minute=map(int,s['at'].split(':'));at=hour*3600+minute*60
        if f!='time_mean':
            actions=[action(s['target'],s['service'])]
            if f=='time_pair':actions.append(action(s['second'],'turn_on' if s['service']=='turn_off' else 'turn_off'))
            add('time_and_next_day',{},[(at-1,{},[]),(at,{},actions),(at+1,{},[]),(at+86400,{},actions)])
            add('sensor_event_before',{},[(1,{s['distractor']:'off'},[]),(at-1,{},[])])
            add('jump_over_time',{},[(at+1,{},[[*x] for x in actions])])
            # 中文：时间触发跳越时动作时间是预约时刻，不是采样到达时刻。
            for row in cases[-1]['steps']:
                for call in row['expected_calls']:call[0]=at
        else:
            a,b=s['sensors'];v=s['threshold']
            for name,va,vb,service in [('above',v+2,v+4,'turn_on'),('equal',v-2,v+2,'turn_off'),('below',v-4,v+2,'turn_off')]:
                add(name,{a:va,b:vb},[(at-1,{},[]),(at,{},[action(s['target'],service)]),(at+1,{},[])])
            add('sensor_change_only',{a:v-3,b:v-3},[(1,{a:v+8},[]),(at-1,{},[])])
    elif f=='mode_group':
        other='home' if s['to']!='home' else 'away';actions=[action(e,s['service']) for e,x in world['entities'].items() if s['tag'] in x['tags']]
        add('two_mode_entries',{s['mode']:other},[(1,{s['mode']:s['to']},actions),(2,{s['mode']:s['to']},[]),(3,{s['mode']:other},[]),(4,{s['mode']:s['to']},actions)])
        add('initial_mode',{s['mode']:s['to']},[(1,{},[]),(2,{s['distractor']:'off'},[])])
        add('other_mode',{s['mode']:other},[(1,{s['mode']:'vacation'},[])])
    elif f=='mode_branch':
        other='guest' if s['to']!='guest' else 'away';v=s['threshold']
        for name,reading,service in [('above',v+1,'turn_on'),('equal',v,'turn_off'),('below',v-1,'turn_off')]:
            add(name,{s['mode']:other,s['sensor']:reading},[(1,{s['mode']:s['to']},[action(s['target'],service)]),(2,{s['mode']:s['to']},[])])
        add('sensor_change_only',{s['mode']:s['to'],s['sensor']:v-1},[(1,{s['sensor']:v+1},[])])
        add('initial_mode',{s['mode']:s['to'],s['sensor']:v+1},[(1,{},[])])
        add('second_branch',{s['mode']:other,s['sensor']:v+1},[(1,{s['mode']:s['to']},[action(s['target'],'turn_on')]),(2,{s['mode']:other,s['sensor']:v-1},[]),(3,{s['mode']:s['to']},[action(s['target'],'turn_off')])])
    elif f=='interval_weather':
        interval=s['interval']
        for rain,service in [(True,'turn_off'),(False,'turn_on')]:
            add('rain' if rain else 'dry',{},[(interval-1,{},[]),(interval,{},[action(s['target'],service)]),(interval+1,{},[]),(interval*2,{},[action(s['target'],service)])],rain)
        add('no_early_check',{},[(1,{s['distractor']:'off'},[]),(interval-1,{},[])],False)
    else:raise ValueError(f)
    return cases


def grade_easy(rule, cases, world):
    """中文：逐时刻比较冻结预期与模拟后端记录，不通过模型推测执行结果。"""
    results=[]
    for case in cases:
        data=deepcopy(world);data['memory']={}
        for eid,value in case['initial'].items():data['entities'][eid]['state']=value
        if case['rain'] is not None:data['weather']['rain']=case['rain']
        home=Home(data);engine=Engine(home,rule);failure=None
        try:
            for step in case['steps']:
                engine.step(step['time'],step['states'])
                calls=[[entry['time'],c['domain'],c['service'],c['data'].get('entity_id')] for entry in engine.trace for c in entry['calls']]
                states={e:x['state'] for e,x in home.data['entities'].items()}
                key=lambda x:json.dumps(x,ensure_ascii=False)
                if sorted(calls,key=key)!=sorted(step['expected_calls'],key=key) or states!=step['expected_states']:
                    failure={'time':step['time'],'expected_calls':step['expected_calls'],'actual_calls':calls,
                        'state_mismatches':{e:{'expected':v,'actual':states.get(e)} for e,v in step['expected_states'].items() if states.get(e)!=v}}
                    break
        except Exception as exc:failure={'error':type(exc).__name__+': '+str(exc)}
        results.append({'name':case['name'],'passed':failure is None,'failure':failure})
    return {'passed':all(x['passed'] for x in results),'passed_scenarios':sum(x['passed'] for x in results),
            'total_scenarios':len(results),'scenarios':results}


def verify_dataset(folder):
    """中文：校验冻结数据及用于新实验的评分代码，避免三组期间换题或换判据。"""
    folder=Path(folder);manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    for relative,want in manifest['hashes'].items():
        if hashlib.sha256((folder/relative).read_bytes()).hexdigest()!=want:raise ValueError('冻结数据改变：'+relative)
    for name,want in manifest['code_hashes'].items():
        if hashlib.sha256((Path(__file__).parent/name).read_bytes()).hexdigest()!=want:raise ValueError('冻结代码改变：'+name)


def canonical_probe(spec, world):
    """中文：仅用于评分器预检的手写规则，不写入题目、参考库或模型提示，不计模型成绩。"""
    s=spec;f=s['family'];trigger={};code=''
    def call(eid,service):
        """中文：给预检规则产生一个确定的允许服务表达式。"""
        return f"hass.services.call({world['entities'][eid]['domain']!r}, {service!r}, {{'entity_id': {eid!r}}})"
    if f in {'numeric_above','numeric_below'}:
        trigger={'kind':'numeric_state','entity_id':s['sensor'],s['op']:s['threshold']}
        gate='off' if s['service']=='turn_on' else 'on';code=f"if hass.states.get({s['target']!r}).state == {gate!r}:\n    "+call(s['target'],s['service'])
    elif f in {'state_action','state_gate'}:
        trigger={'kind':'state','entity_id':s['entity'],'to':s['to']};code=call(s['target'],s['service'])
        if f=='state_gate':code=f"if hass.states.get({s['gate']!r}).state == {s['gate_state']!r}:\n    "+code
    elif f in {'time_single','time_pair','time_mean'}:
        trigger={'kind':'time','at':s['at']}
        if f=='time_mean':
            a,b=s['sensors'];code=f"value = (float(hass.states.get({a!r}).state) + float(hass.states.get({b!r}).state)) / 2\nif value > {s['threshold']}:\n    "+call(s['target'],'turn_on')+'\nelse:\n    '+call(s['target'],'turn_off')
        else:
            code=call(s['target'],s['service'])
            if f=='time_pair':code+='\n'+call(s['second'],'turn_on' if s['service']=='turn_off' else 'turn_off')
    elif f=='mode_group':
        trigger={'kind':'state','entity_id':s['mode'],'to':s['to']}
        code=f"for device in devices:\n    if {s['tag']!r} in device['tags']:\n        hass.services.call(device['domain'], {s['service']!r}, {{'entity_id': device['entity_id']}})"
    elif f=='mode_branch':
        trigger={'kind':'state','entity_id':s['mode'],'to':s['to']}
        code=f"if float(hass.states.get({s['sensor']!r}).state) > {s['threshold']}:\n    "+call(s['target'],'turn_on')+'\nelse:\n    '+call(s['target'],'turn_off')
    elif f=='interval_weather':
        trigger={'kind':'interval','seconds':s['interval']}
        code="if home.weather()['rain']:\n    "+call(s['target'],'turn_off')+'\nelse:\n    '+call(s['target'],'turn_on')
    return {'name':'preflight_probe','trigger':trigger,'script':code,'intent':'仅评分器预检','plan':['按规格执行']}


def preflight():
    """中文：150套规格检查手写探针通过，并拒绝不动作、额外操作及错误参数等变异规则。"""
    from core import validate_rule
    records=[]
    for reference,count in [(True,5),(False,10)]:
        for family in FAMILIES:
            for index in range(count):
                spec,world=make_spec(family,index,reference);cases=make_cases(spec,world);rule=canonical_probe(spec,world)
                validate_rule(rule,world);good=grade_easy(rule,cases,world)
                if not good['passed']:raise ValueError('预检正确规则失败：'+str((family,index,good)))
                mutants=[];idle=deepcopy(rule);idle['script']='pass';mutants.append(idle)
                extra=deepcopy(rule);extra['script']+='\nhass.services.call("notify", "demo", {"message": "额外提醒"})';mutants.append(extra)
                altered=deepcopy(rule)
                if 'above' in altered['trigger']:altered['trigger']['above']+=3
                elif 'below' in altered['trigger']:altered['trigger']['below']-=3
                elif altered['trigger']['kind']=='time':altered['trigger']['at']='23:59'
                elif altered['trigger']['kind']=='interval':altered['trigger']['seconds']+=11
                else:altered['trigger']['to']='unreachable_mode'
                mutants.append(altered)
                rejected=[not grade_easy(x,cases,world)['passed'] for x in mutants]
                if not all(rejected):raise ValueError('变异规则未被拒绝：'+str((family,index,rejected)))
                records.append({'family':family,'variant':index,'reference':reference,'scenarios':len(cases),'good_passed':True,'mutants_rejected':len(rejected)})
    return {'specifications':len(records),'scenarios':sum(x['scenarios'] for x in records),
            'mutants_rejected':sum(x['mutants_rejected'] for x in records),'records':records}
