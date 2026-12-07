"""中文：为50题实验定义可审计任务规格，并用独立状态机计算行为判据。"""

from copy import deepcopy
import math

from fixtures import make_home
from runtime import Home, Engine


FAMILIES = [
    ('threshold', 'conditional_loop', 'health'),
    ('schedule', 'conditional_loop', 'efficiency'),
    ('mode_group', 'state_machine', 'personalization'),
    ('mode_branch', 'state_machine', 'health'),
    ('duration', 'poll_timeout', 'safety'),
    ('cooldown', 'poll_timeout', 'health'),
    ('sequence', 'event_sequence', 'safety'),
    ('double_event', 'event_sequence', 'personalization'),
    ('aggregate', 'aggregation', 'health'),
    ('power', 'aggregation', 'efficiency'),
]


def make_world(namespace):
    """中文：把现有模拟家庭重命名成参考家庭或测试家庭；不接触真实HA。"""
    source = make_home()
    entities, roles = {}, {}
    for eid, value in source['entities'].items():
        domain, tail = eid.split('.', 1)
        role = tail.removeprefix('demo_').removeprefix('simuhome_living_room_')
        target = domain + '.' + namespace + '_' + role
        entities[target] = deepcopy(value)
        roles[role] = target
    for role, label, state in [('heater_power', '电暖器功率', '600'), ('fan_power', '风扇功率', '80')]:
        target = 'sensor.' + namespace + '_' + role
        entities[target] = {'name': label, 'state': state, 'tags': [], 'attributes': {}, 'domain': 'sensor'}
        roles[role] = target
    return {'entities': entities, 'weather': deepcopy(source['weather']), 'memory': {}}, roles


def make_contract(family, index, split):
    """中文：参考与测试使用分离的家庭、阈值、时间或设备组合，固定后不随答案修改。"""
    world, roles = make_world('ref' if split == 'reference' else 'test' + str(index % 3 + 1))
    offset = 0 if split == 'reference' else 1
    number = index + 1
    spec = {'family': family, 'split': split, 'variant': index}
    if family in {'duration', 'cooldown', 'sequence'}:
        spec['notification'] = '只需发送非空提醒，不限定提醒措辞'
    r = roles
    if family == 'threshold':
        sensors = ['pm10', 'humidity', 'bedroom_temperature', 'study_temperature', 'humidity']
        targets = ['purifier', 'dehumidifier', 'fan', 'heater', 'dehumidifier']
        reference = [60, 65, 26, 18, 40]; testing = [75, 72, 29, 20, 35]
        spec.update(sensor=r[sensors[index]], target=r[targets[index]], gate=r[targets[index]],
                    gate_state='off' if index < 4 else 'on', service='turn_on' if index < 4 else 'turn_off',
                    op='above' if index < 3 else 'below', threshold=(reference if offset == 0 else testing)[index])
    elif family == 'schedule':
        spec.update(at=f'{(7 if offset == 0 else 20) + index % 3:02d}:{(5 if offset == 0 else 12) + index * 3:02d}',
                    off_tag=['nonessential', 'water_valve', 'vacation_off', 'nonessential', 'irrigation'][index],
                    on_tag=['essential', 'welcome', 'essential', 'guest', None][index], rain_sensitive=index == 4)
    elif family == 'mode_group':
        spec.update(to=['away', 'sleep', 'vacation', 'guest', 'home'][(index + offset) % 5],
                    from_state='away' if index == 4 else None,
                    off_tag=['nonessential', 'vacation_off', 'water_valve', 'nonessential', 'vacation_off'][(index + offset) % 5],
                    on_tag=['essential', 'welcome', 'guest', 'essential', 'welcome'][(index + offset) % 5],
                    mode=r['home_mode'])
        if spec['from_state'] == spec['to']: spec['from_state'] = 'sleep'
    elif family == 'mode_branch':
        spec.update(mode=r['home_mode'], to=['sleep', 'home', 'vacation', 'guest', 'away'][(index + offset) % 5],
                    target=r[['fan', 'dehumidifier', 'purifier', 'fan', 'dehumidifier'][index]],
                    sensor=r[['bedroom_temperature', 'humidity', 'pm10', 'study_temperature', 'humidity'][index]],
                    threshold=([27, 60, 80, 28, 65] if offset == 0 else [29, 70, 95, 30, 72])[index], op='above')
    elif family == 'duration':
        spec.update(entity=r[['door', 'motion', 'leak', 'smoke', 'presence'][index]],
                    to='off' if index == 1 else 'on', seconds=30 * number + 15 * offset)
    elif family == 'cooldown':
        spec.update(sensor=r[['pm10', 'humidity', 'bedroom_temperature', 'study_temperature', 'pm10'][index]],
                    interval=30 + index * 15, cooldown=(3 if offset == 0 else 5) * (30 + index * 15),
                    threshold=([100, 60, 28, 28, 150] if offset == 0 else [120, 70, 30, 31, 180])[index])
    elif family == 'sequence':
        pairs = [('door', 'motion'), ('presence', 'motion'), ('door', 'presence'), ('motion', 'presence'), ('presence', 'door')]
        a, b = pairs[(index + offset) % 5]
        spec.update(first=r[a], second=r[b], window=20 * number + 15 * offset, consume=True)
    elif family == 'double_event':
        spec.update(entity=r[['motion', 'door', 'presence', 'motion_2', 'motion_3'][index]],
                    window=20 * number + 15 * offset, target=r[['hall', 'night', 'tv', 'camera', 'coffee'][(index + offset) % 5]], consume=True)
    elif family == 'aggregate':
        spec.update(at=f'{(8 if offset == 0 else 16) + index % 3:02d}:{10 + index * 5:02d}',
                    operation=['mean', 'max', 'min', 'difference', 'vote'][index], target=r['hall'] if index == 4 else r['fan'],
                    sensors=[r['bedroom_temperature'], r['study_temperature']] if index < 3 else
                            ([r['bedroom_temperature'], r['outdoor_temperature']] if index == 3 else [r['motion'], r['motion_2'], r['motion_3']]),
                    threshold=([27, 30, 22, 4, 2] if offset == 0 else [29, 32, 24, 6, 2])[index],
                    op='at_least' if index == 4 else 'above')
    elif family == 'power':
        groups = [('tv', 'coffee'), ('coffee', 'heater'), ('heater', 'fan'), ('tv', 'fan'), ('tv', 'coffee', 'heater')]
        group = groups[(index + offset) % 5]
        spec.update(sensors=[r[x + '_power'] for x in group], target=r[group[-1]],
                    threshold=800 + index * 200 + offset * 100, interval=30 + index * 15)
    else: raise ValueError('未知任务族：' + family)
    return spec, world


def clock_seconds(value):
    """中文：将HH:MM转换为一天内秒数。"""
    hour, minute = map(int, value.split(':'))
    return hour * 3600 + minute * 60


def contract_requirements(spec, world):
    """中文：把独立规格转成人类可核对的要求，供DeepSeek构建完整中文问题。"""
    def label(eid):
        """中文：用实体名称和ID帮助出题者准确区分设备。"""
        return world['entities'][eid]['name'] + '（' + eid + '）'
    f = spec['family']
    if f == 'threshold':
        return f"当{label(spec['sensor'])}新进入严格{'大于' if spec['op']=='above' else '小于'}{spec['threshold']}区间时，仅当{label(spec['gate'])}为{spec['gate_state']}才对{label(spec['target'])}调用{spec['service']}；加载时已在区间内不算新事件，其他设备不动。"
    if f == 'schedule':
        return f"每天{spec['at']}遍历设备，关闭标签为{spec['off_tag']}的全部设备" + (f"，开启标签为{spec['on_tag']}的全部设备" if spec['on_tag'] else '') + ('；但浇水组要先查询home.weather()，rain为真则关，为假则开' if spec['rain_sensitive'] else '') + '；仅在规定时间执行，不改其他设备。'
    if f == 'mode_group':
        start = f"从{spec['from_state']}切到" if spec['from_state'] else '切换到'
        return f"当家庭模式{label(spec['mode'])}{start}{spec['to']}时，关闭{spec['off_tag']}标签组、开启{spec['on_tag']}标签组；已有该模式不当作切换，其他设备不动。"
    if f == 'mode_branch':
        return f"仅当家庭模式{label(spec['mode'])}切换到{spec['to']}时，读取{label(spec['sensor'])}，严格大于{spec['threshold']}则开启{label(spec['target'])}，否则关闭；传感器单独变化不触发，其他设备不动。"
    if f == 'duration':
        return f"{label(spec['entity'])}新变为{spec['to']}并持续{spec['seconds']}秒后发一次提醒，中途离开该状态取消计时；若再次进入则重新计时，持续不变不重复提醒，加载时已经是目标状态不开始计时。"
    if f == 'cooldown':
        return f"每{spec['interval']}秒检查{label(spec['sensor'])}；严格大于{spec['threshold']}才发提醒，首次满足可提醒，相邻提醒至少间隔{spec['cooldown']}秒；等于阈值不提醒，冷却未满不重复。"
    if f == 'sequence':
        return f"先发生{label(spec['first'])}从off变on，再在严格晚于前者且不超过{spec['window']}秒时发生{label(spec['second'])}从off变on，才发一次提醒；乱序、超时和无前序不提醒，一次匹配后消费前序，不能重复使用。"
    if f == 'double_event':
        return f"{label(spec['entity'])}在{spec['window']}秒内先后两次从off变on才开启{label(spec['target'])}；两次间必须有off，超时则把后一次作为新第一事件，配对后清空，第三次不能复用已消费的第一对；其他设备不动。"
    if f == 'aggregate':
        operation={'mean':'平均值','max':'最大值','min':'最小值','difference':'第一个减第二个的差值','vote':'状态为on的传感器数量'}[spec['operation']]
        return f"每天{spec['at']}读取" + '、'.join(label(x) for x in spec['sensors']) + f"，计算{operation}，{'至少' if spec['op']=='at_least' else '严格大于'}{spec['threshold']}则开启{label(spec['target'])}，否则关闭；传感器变化本身不触发，其他设备不动。"
    if f == 'power':
        return f"每{spec['interval']}秒汇总" + '、'.join(label(x) for x in spec['sensors']) + f"的功率；总和严格大于{spec['threshold']}且{label(spec['target'])}当前为on时仅关闭该低优先设备；已关闭不重复操作，其他设备保持。"
    raise ValueError(f)


def scenarios(spec):
    """中文：独立生成正常、边界、取消、乱序和重复等反事实输入，不提供给待测模型。"""
    f = spec['family']; cases=[]
    def add(name, initial, steps, rain=None):
        """中文：创建独立场景，时间单调且每次从新家庭开始。"""
        cases.append({'name':name,'initial':initial,'steps':[{'time':t,'states':u} for t,u in steps], 'rain':rain})
    if f == 'threshold':
        value=spec['threshold']; direction=1 if spec['op']=='above' else -1
        for name,delta,gate in [('positive',1,spec['gate_state']),('equal',0,spec['gate_state']),('wrong_side',-1,spec['gate_state']),('gate_false',1,'on' if spec['gate_state']=='off' else 'off')]:
            add(name,{spec['sensor']:str(value-direction*2),spec['gate']:gate},[(1,{spec['sensor']:str(value+direction*delta)})])
        add('initially_true',{spec['sensor']:str(value+direction*2),spec['gate']:spec['gate_state']},[(1,{})])
        add('stay_inside',{spec['sensor']:str(value-direction*2),spec['gate']:spec['gate_state']},[(1,{spec['sensor']:str(value+direction)}),(2,{spec['sensor']:str(value+direction*2)})])
    elif f in {'schedule','aggregate'}:
        at=clock_seconds(spec['at'])
        if f=='schedule':
            add('time_boundary',{},[(at-1,{}),(at,{})])
            add('no_early_fire',{},[(at-2,{})])
            add('next_day',{},[(at,{}),(86400+at,{})])
            add('rain_true',{},[(at,{})],True);add('rain_false',{},[(at,{})],False)
        else:
            for name,offset in [('above',1),('equal',0),('below',-1)]:
                if spec['operation']=='vote': vals=['on']*max(0,min(3,spec['threshold']+offset))+['off']*3
                elif spec['operation']=='difference': vals=[str(20+spec['threshold']+offset),'20']
                else: vals=[str(spec['threshold']+offset)]*len(spec['sensors'])
                add(name,dict(zip(spec['sensors'],vals)),[(at-1,{}),(at,{})])
            add('no_early_fire',{},[(at-1,{})])
            add('sensor_only',{},[(1,{spec['sensors'][0]:'35' if spec['operation']!='vote' else 'on'})])
    elif f in {'mode_group','mode_branch'}:
        start=spec.get('from_state') or ('away' if spec['to']!='away' else 'home')
        add('transition',{spec['mode']:start},[(1,{spec['mode']:spec['to']})])
        add('initially_target',{spec['mode']:spec['to']},[(1,{})])
        add('wrong_mode',{spec['mode']:start},[(1,{spec['mode']:'unrelated'})])
        if f=='mode_branch':
            for name,delta in [('condition_above',1),('condition_equal',0),('condition_below',-1)]:
                add(name,{spec['mode']:start,spec['sensor']:str(spec['threshold']+delta)},[(1,{spec['mode']:spec['to']})])
            add('sensor_without_mode',{spec['mode']:spec['to']},[(1,{spec['sensor']:str(spec['threshold']+2)})])
        else:
            add('same_mode_repeat',{spec['mode']:start},[(1,{spec['mode']:spec['to']}),(2,{spec['mode']:spec['to']})])
            if spec.get('from_state'):add('wrong_origin',{spec['mode']:'unrelated'},[(1,{spec['mode']:spec['to']})])
    elif f=='duration':
        eid=spec['entity']; target=spec['to']; opposite='off' if target=='on' else 'on';wait=spec['seconds']
        add('boundary',{eid:opposite},[(10,{eid:target}),(10+wait-1,{}),(10+wait,{})])
        add('cancel',{eid:opposite},[(10,{eid:target}),(10+wait-1,{eid:opposite}),(10+wait+1,{})])
        add('initially_true',{eid:target},[(wait+20,{})])
        add('no_repeat',{eid:opposite},[(10,{eid:target}),(10+wait,{}),(20+wait,{})])
        add('restart',{eid:opposite},[(10,{eid:target}),(11,{eid:opposite}),(12,{eid:target}),(11+wait,{}),(12+wait,{})])
    elif f=='cooldown':
        every=spec['interval'];limit=spec['threshold'];cool=spec['cooldown']
        steps=[(t,{}) for t in range(every,every+cool+1,every)]
        add('cooldown_boundary',{spec['sensor']:str(limit+1)},steps)
        add('equal',{spec['sensor']:str(limit)},steps)
        add('low',{spec['sensor']:str(limit-1)},steps)
        add('becomes_high',{spec['sensor']:str(limit-1)},[(every,{}),(2*every,{spec['sensor']:str(limit+1)})])
        add('before_first_poll',{spec['sensor']:str(limit+1)},[(every-1,{})])
    elif f=='sequence':
        a,b,w=spec['first'],spec['second'],spec['window'];initial={a:'off',b:'off'}
        add('ordered',initial,[(10,{a:'on'}),(11,{b:'on'})])
        add('at_window',initial,[(10,{a:'on'}),(10+w,{b:'on'})])
        add('expired',initial,[(10,{a:'on'}),(11+w,{b:'on'})])
        add('reversed',initial,[(10,{b:'on'}),(11,{a:'on'})])
        add('no_first',initial,[(10,{b:'on'})])
        add('consumed',initial,[(10,{a:'on'}),(11,{b:'on'}),(12,{b:'off'}),(13,{b:'on'})])
    elif f=='double_event':
        e,w=spec['entity'],spec['window'];initial={e:'off',spec['target']:'off'}
        add('paired',initial,[(10,{e:'on'}),(11,{e:'off'}),(10+w,{e:'on'})])
        add('single',initial,[(10,{e:'on'})])
        add('expired',initial,[(10,{e:'on'}),(11,{e:'off'}),(11+w,{e:'on'})])
        add('no_second_edge',initial,[(10,{e:'on'}),(11,{e:'on'})])
        add('consumed',initial,[(10,{e:'on'}),(11,{e:'off'}),(12,{e:'on'}),(13,{e:'off'}),(14,{e:'on'})])
    elif f=='power':
        for name,offset,target in [('above',1,'on'),('equal',0,'on'),('below',-1,'on'),('already_off',1,'off')]:
            initial={e:'0' for e in spec['sensors']};initial[spec['sensors'][0]]=str(spec['threshold']+offset);initial[spec['target']]=target
            add(name,initial,[(spec['interval'],{})])
        add('no_early_poll',{},[(spec['interval']-1,{})])
        initial={e:'0' for e in spec['sensors']};initial[spec['sensors'][0]]=str(spec['threshold']+1);initial[spec['target']]='on'
        add('no_repeat_after_off',initial,[(spec['interval'],{}),(2*spec['interval'],{})])
    return cases


def oracle(spec, world, case):
    """中文：直接解释任务规格计算期望轨迹，不读取参考脚本或待测脚本，也不调用Engine。"""
    states={e:v['state'] for e,v in world['entities'].items()};states.update(case['initial'])
    log=[];snapshots=[];last_time=0;pending=None;first=None;last_notice=-math.inf
    f=spec['family'];rain=world['weather']['rain'] if case['rain'] is None else case['rain']
    def act(time, entity, service):
        """中文：记录规格要求的设备动作，并更新期望状态。"""
        states[entity]='on' if service=='turn_on' else 'off'
        log.append((time,entity.split('.')[0],service,entity))
    def notice(time):
        """中文：通知按是否触发及次数评估，不强求自然语言措辞完全一致。"""
        log.append((time,'notify','demo',None))
    def group(time,tag,service):
        """中文：仅对指定标签设备操作，不使用待测脚本提供的选择结果。"""
        if tag:
            for eid,item in world['entities'].items():
                if tag in item['tags']:act(time,eid,service)
    for step in case['steps']:
        t=step['time'];before=dict(states);states.update({e:str(v) for e,v in step['states'].items()})
        changed={e for e in step['states'] if before[e]!=states[e]}
        if f=='threshold' and spec['sensor'] in changed:
            old=float(before[spec['sensor']]);new=float(states[spec['sensor']]);v=spec['threshold']
            entered=(old<=v<new) if spec['op']=='above' else (old>=v>new)
            if entered and states[spec['gate']]==spec['gate_state']:act(t,spec['target'],spec['service'])
        elif f in {'schedule','aggregate'} and last_time < (t//86400)*86400+clock_seconds(spec['at']) <= t:
            when=(t//86400)*86400+clock_seconds(spec['at'])
            if f=='schedule':
                group(when,spec['off_tag'],'turn_off' if not spec['rain_sensitive'] or rain else 'turn_on')
                group(when,spec['on_tag'],'turn_on')
            else:
                vals=[float(states[e]) for e in spec['sensors']] if spec['operation']!='vote' else [states[e]=='on' for e in spec['sensors']]
                op=spec['operation'];value=sum(vals)/len(vals) if op=='mean' else max(vals) if op=='max' else min(vals) if op=='min' else vals[0]-vals[1] if op=='difference' else sum(vals)
                passed=value>=spec['threshold'] if spec['op']=='at_least' else value>spec['threshold']
                act(when,spec['target'],'turn_on' if passed else 'turn_off')
        elif f in {'mode_group','mode_branch'} and spec['mode'] in changed:
            eid=spec['mode'];entered=states[eid]==spec['to'] and (not spec.get('from_state') or before[eid]==spec['from_state'])
            if entered:
                if f=='mode_group':group(t,spec['off_tag'],'turn_off');group(t,spec['on_tag'],'turn_on')
                else:act(t,spec['target'],'turn_on' if float(states[spec['sensor']])>spec['threshold'] else 'turn_off')
        elif f=='duration':
            eid=spec['entity']
            if eid in changed:pending=t+spec['seconds'] if states[eid]==spec['to'] else None
            if pending is not None and t>=pending:notice(pending);pending=None
        elif f in {'cooldown','power'} and t//spec['interval']>last_time//spec['interval']:
            if f=='cooldown':
                if float(states[spec['sensor']])>spec['threshold'] and t-last_notice>=spec['cooldown']:notice(t);last_notice=t
            elif sum(float(states[e]) for e in spec['sensors'])>spec['threshold'] and states[spec['target']]=='on':act(t,spec['target'],'turn_off')
        elif f=='sequence':
            for eid in step['states']:
                if eid not in changed or states[eid]!='on':continue
                if eid==spec['first']:first=t
                elif eid==spec['second'] and first is not None and 0<t-first<=spec['window']:notice(t);first=None
        elif f=='double_event' and spec['entity'] in changed and states[spec['entity']]=='on':
            if first is not None and 0<t-first<=spec['window']:act(t,spec['target'],'turn_on');first=None
            else:first=t
        snapshots.append({'time':t,'states':dict(states),'calls':list(log)})
        last_time=t
    return snapshots


def grade(rule, spec, world):
    """中文：逐场景逐步比较动作时刻、次数和全体设备状态，保留异常与失败细节。"""
    results=[]
    for case in scenarios(spec):
        data=deepcopy(world)
        for e,value in case['initial'].items():data['entities'][e]['state']=value
        if case['rain'] is not None:data['weather']['rain']=case['rain']
        home=Home(data);engine=Engine(home,rule);expect=oracle(spec,world,case);failure=None
        try:
            for step,gold in zip(case['steps'],expect):
                engine.step(step['time'],step['states'])
                calls=[(entry['time'],c['domain'],c['service'],c['data'].get('entity_id')) for entry in engine.trace for c in entry['calls']]
                if any(c['domain']=='notify' and not c['data'].get('message','').strip() for c in home.calls):
                    failure={'time':step['time'],'error':'提醒内容不能为空'}
                    break
                order=lambda item:json_key(item)
                actual_states={e:v['state'] for e,v in home.data['entities'].items()}
                if sorted(calls,key=order)!=sorted(gold['calls'],key=order) or actual_states!=gold['states']:
                    failure={'time':step['time'],'expected_calls':gold['calls'],'actual_calls':calls,
                             'state_mismatches':{e:{'expected':v,'actual':actual_states.get(e)} for e,v in gold['states'].items() if actual_states.get(e)!=v}}
                    break
        except Exception as exc:failure={'error':type(exc).__name__+': '+str(exc)}
        results.append({'name':case['name'],'passed':failure is None,'failure':failure})
    return {'passed':all(x['passed'] for x in results),'passed_scenarios':sum(x['passed'] for x in results),
            'total_scenarios':len(results),'scenarios':results}


def json_key(item):
    """中文：同一时刻的独立设备操作不强制顺序，同时保留重复次数与事件时刻。"""
    return (item[0],item[1],item[2],item[3] or '')
