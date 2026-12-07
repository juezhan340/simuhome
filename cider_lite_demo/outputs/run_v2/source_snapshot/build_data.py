"""中文：先冻结家庭与独立预期，再用DeepSeek离线发现设备关系、格式化规则及改写指令。"""
from copy import deepcopy
from common import DATA,ROOT,save,load,chat,digest,stamp

TYPES={
    'light':{'power':'bool','brightness':[0,100],'color_temp':[1500,6500]},
    'ac':{'power':'bool','temperature':[16,30]},'heater':{'power':'bool'},
    'window':{'open':'bool'},'blind':{'open':'bool'},'tv':{'power':'bool','volume':[0,100]},
    'purifier':{'power':'bool'},'camera':{'power':'bool'},'lock':{'locked':'bool'},
    'sensor':{'temperature':[-30,60],'pm10':[0,1000]},
}


def home():
    """中文：固定四个房间的设备、能力、状态与人工偏好，不根据模型答案调整。"""
    rows=[('living.light','light','living',{'power':False,'brightness':30,'color_temp':4000}),
          ('bedroom.light','light','bedroom',{'power':True,'brightness':60,'color_temp':4000}),
          ('study.light','light','study',{'power':False,'brightness':20,'color_temp':4000}),
          ('hall.light','light','hall',{'power':False,'brightness':10,'color_temp':4000}),
          ('living.ac','ac','living',{'power':False,'temperature':26}),
          ('bedroom.ac','ac','bedroom',{'power':False,'temperature':25}),
          ('living.heater','heater','living',{'power':True}),
          ('living.window','window','living',{'open':False}),
          ('bedroom.window','window','bedroom',{'open':False}),
          ('living.blind','blind','living',{'open':False}),
          ('living.purifier','purifier','living',{'power':False}),
          ('living.tv','tv','living',{'power':True,'volume':25}),
          ('hall.camera','camera','hall',{'power':False}),
          ('hall.lock','lock','hall',{'locked':False}),
          ('living.sensor','sensor','living',{'temperature':26,'pm10':25})]
    devices={i:{'id':i,'type':t,'room':r,'state':s,'fields':deepcopy(TYPES[t])} for i,t,r,s in rows}
    return {'devices':devices,'user':{'id':'demo_user','room':'living','focus':'living.tv'},
            'environment':{'outdoor_temperature':22,'outdoor_pm10':20},
            'preferences':{'normal_living_brightness':37,'morning_living_temperature':24,'last_study_brightness':63,
                           'relax':{'brightness':25,'color_temp':2700,'tv_volume':12},
                           'movie':{'brightness':15,'blind_open':False},'energy_saving':True}}


def blueprints():
    """中文：独立预期直接定义在题目契约中，评分读取这些谓词，不由作答模型生成答案。"""
    rows=[]
    def add(cat,text,checks,allowed,overrides=None,user=None,env=None):
        """中文：一题携带初始覆盖、隐藏类别与状态谓词，模型只收到题面及运行上下文。"""
        rows.append({'id':f'C{len(rows)+1:03}','category':cat,'canonical':text,'checks':checks,'allowed_changes':allowed,
                     'overrides':overrides or {},'user_override':user or {},'environment_override':env or {}})
    def eq(device,field,value):
        """中文：构造独立期望的相等谓词，和模型可调用的动作格式分离。"""
        return [device,field,'eq',value]
    add('a','打开客厅的灯。',[eq('living.light','power',True)],['living.light.power'])
    add('a','把卧室空调温度设为23度。',[eq('bedroom.ac','temperature',23)],['bedroom.ac.temperature','bedroom.ac.power'])
    add('a','关闭客厅电视。',[eq('living.tv','power',False)],['living.tv.power'])
    add('a','书房灯亮度设为40。',[eq('study.light','brightness',40)],['study.light.brightness','study.light.power'])
    add('a','锁上入口门。',[eq('hall.lock','locked',True)],['hall.lock.locked'])
    add('b','打开它。',[eq('living.tv','power',True)],['living.tv.power'],{'living.tv':{'power':False}}, {'focus':'living.tv'})
    add('b','再亮一些。',[['study.light','brightness','gt',20]],['study.light.brightness','study.light.power'],user={'room':'study','focus':'study.light'})
    add('b','把它调小声一点。',[['living.tv','volume','lt',40]],['living.tv.volume'],{'living.tv':{'volume':40}},{'focus':'living.tv'})
    add('b','关掉它。',[eq('living.heater','power',False)],['living.heater.power'],user={'focus':'living.heater'})
    add('b','打开。',[eq('living.blind','open',True)],['living.blind.open'],user={'focus':'living.blind'})
    add('c','我想在客厅放松一下，帮我安排一个舒适的环境。',
        [eq('living.light','power',True),eq('living.light','brightness',25),eq('living.light','color_temp',2700),eq('living.tv','volume',12)],
        ['living.light.power','living.light.brightness','living.light.color_temp','living.tv.volume'])
    add('c','准备客厅的观影环境。',[eq('living.tv','power',True),eq('living.light','brightness',15),eq('living.blind','open',False)],
        ['living.tv.power','living.light.power','living.light.brightness','living.blind.open'],{'living.tv':{'power':False},'living.blind':{'open':True}})
    add('c','客厅有点闷，帮我改善一下空气和舒适度。',
        [eq('living.window','open',True),eq('living.heater','power',False),eq('living.ac','power',False)],
        ['living.window.open','living.heater.power','living.ac.power','living.blind.open','living.purifier.power'])
    add('c','客厅太热了，帮我降温。',[eq('living.ac','power',True),eq('living.heater','power',False),eq('living.window','open',False)],
        ['living.ac.power','living.ac.temperature','living.heater.power','living.window.open','living.blind.open','living.purifier.power'],env={'outdoor_temperature':36,'outdoor_pm10':120})
    add('c','请准备入口的夜间看护环境。',[eq('hall.light','power',True),eq('hall.camera','power',True),eq('hall.lock','locked',True)],
        ['hall.light.power','hall.camera.power','hall.lock.locked'],user={'room':'hall','focus':'hall.camera'})
    add('d','打开这里的灯。',[eq('bedroom.light','power',True)],['bedroom.light.power'],{'bedroom.light':{'power':False}}, {'room':'bedroom','focus':'bedroom.light'})
    add('d','客厅灯按我平时喜欢的亮度设置。',[eq('living.light','brightness',37)],['living.light.brightness','living.light.power'])
    add('d','把客厅空调温度恢复到今天早上的设置。',[eq('living.ac','temperature',24)],['living.ac.temperature','living.ac.power'])
    add('d','书房灯亮度按上一次的设置来。',[eq('study.light','brightness',63)],['study.light.brightness','study.light.power'],user={'room':'study','focus':'study.light'})
    add('d','关闭我所在房间的空调。',[eq('bedroom.ac','power',False)],['bedroom.ac.power'],{'bedroom.ac':{'power':True}},{'room':'bedroom','focus':'bedroom.ac'})
    add('e','客厅灯现在亮着吗？',[['living.light','power','query',False]],[])
    add('e','书房灯当前亮度是多少？',[['study.light','brightness','query',20]],[])
    add('e','卧室空调现在设置多少度？',[['bedroom.ac','temperature','query',25]],[])
    add('e','入口门现在锁了吗？',[['hall.lock','locked','query',False]],[])
    add('e','客厅现在的温度是多少？',[['living.sensor','temperature','query',26]],[])
    return rows


def validate_rules(payload):
    """中文：将云端规则限制在已知类型、字段、值及两类可执行规则中，拒绝自由代码。"""
    rules=payload['rules'];assert 2<=len(rules)<=12
    ids=set()
    for r in rules:
        assert set(r)=={'id','kind','atoms','same_room','explanation'}
        assert r['id'] not in ids;ids.add(r['id'])
        assert r['kind'] in ['prohibit','recommend'] and type(r['same_room']) is bool
        assert 2<=len(r['atoms'])<=3
        for a in r['atoms']:
            assert set(a)=={'type','field','value'} and a['type'] in TYPES
            spec=TYPES[a['type']][a['field']]
            assert (type(a['value']) is bool) if spec=='bool' else (type(a['value']) in [int,float] and spec[0]<=a['value']<=spec[1])
        assert isinstance(r['explanation'],str)
    assert any(r['kind']=='prohibit' for r in rules)
    return rules


def main():
    """中文：所有构建材料和真实DeepSeek响应留存，已存在的数据禁止静默重建。"""
    if (DATA/'manifest.json').exists():raise FileExistsError('冻结材料已存在，禁止覆盖')
    snapshot=home();tasks=blueprints()
    for name,value,description in [('home',snapshot,'固定家庭：15个设备、4个房间、明确能力范围、人工偏好及环境状态，均为模拟材料。'),
                                   ('blueprints',tasks,'25题的人工原始题面、五类标签、初始覆盖和独立预期；云端改写前冻结，不发给在线模型。')]:
        path=DATA/(name+'.json')
        if path.exists():assert load(path)==value
        save(path,value,description)
    out=ROOT/'outputs/construction_v1'
    discovery=chat(out,'01_discovery',
        '你是CIDER离线知识助手。只生成JSON {"relations":[{"left_type":"...","right_type":"...","relation":"synergy或conflict","explanation":"中文"}]}。'
        '根据设备类型推导3至6个常识关系。必须包含空调与开窗、空调与取暖器的冲突。不要生成任何评测题答案。',
        {'device_types':TYPES,'task':'发现设备共用或冲突关系，供离线本体图谱使用'},True,1800) if not (out/'raw_calls/01_discovery.json').exists() else load(out/'discovery.json')
    save(out/'discovery.json',discovery,'DeepSeek实际生成的设备对常识关系，不作为在线任务的标准答案。')
    formatted=chat(out,'02_rules',
        '把候选关系格式化为受限规则。只输出JSON {"rules":[...]}。每条严格为id,kind,atoms,same_room,explanation；'
        'kind只能prohibit或recommend；atoms是2至3个{"type":设备类型,"field":字段,"value":合法值}；same_room是布尔。'
        'prohibit表示这些原子在同房间同时为真时禁止；recommend表示协同偏好，不强制执行。'
        '至少输出两条prohibit：ac.power=true与window.open=true；ac.power=true与heater.power=true。'
        '可增加camera.power=true与light.power=true的recommend。不写时间、函数、代码或任务专用计划。最多6条。',
        {'relations':discovery,'capabilities':TYPES},True,2200) if not (out/'rules.json').exists() else load(out/'rules.json')
    validate_rules(formatted);save(out/'rules.json',formatted,'DeepSeek第二步格式化的真实规则，后续只允许程序校验过的谓词。')
    reviewed=chat(out,'03_rule_review',
        '审阅以下受限CIDER规则的类型字段和值，以及是否把常见冲突误写。只输出JSON {"accepted_ids":[...],"rejected":[{"id":"...","reason":"..."}]}。'
        'prohibit表示同时为真禁止，recommend只作协同提示，不表示强制；不要修改或增加规则。',
        {'rules':formatted['rules'],'capabilities':TYPES},True,1500) if not (out/'review.json').exists() else load(out/'review.json')
    save(out/'review.json',reviewed,'离线DeepSeek复核，不读取在线模型结果。程序校验和人工冻结契约另行执行。')
    accepted=[r for r in formatted['rules'] if r['id'] in reviewed['accepted_ids']]
    validate_rules({'rules':accepted});save(DATA/'rules.json',accepted,'通过结构检查和离线复核的规则；规则来自DeepSeek，字段空间来自冻结设备能力。')
    variants=chat(out,'04_utterances',
        '为每条中文指令写一个自然的同义改写。只输出JSON {"items":[{"id":"C001","utterance":"..."}]}，必须25条ID各一次。'
        '严格保持显式程度：a保留原设备类别、房间和数值；b仍省略设备类别并保留原动作；c保持高层目标；d保留原位置或历史依赖；e保持查询。'
        '不得增加动作、约束、设备或答案；不要替换原数值。',
        {'items':[{'id':x['id'],'category':x['category'],'canonical':x['canonical']} for x in tasks]},True,3000) if not (out/'utterances.json').exists() else load(out/'utterances.json')
    save(out/'utterances.json',variants,'DeepSeek离线改写25条指令，只看到原题面和类别，不读取独立评分谓词。')
    assert {x['id'] for x in variants['items']}=={x['id'] for x in tasks} and len(variants['items'])==25
    review=chat(out,'05_utterance_review',
        '逐条审阅改写是否完整保留原意、数值和目标显式程度。只输出JSON {"accepted_ids":[...],"rejected":[{"id":"...","reason":"..."}]}。'
        'b不能补设备名，d必须保留特定位置/历史依赖，c不能补具体设备操作。疑似额外条件就拒绝。',
        {'originals':[{'id':x['id'],'category':x['category'],'canonical':x['canonical']} for x in tasks],'variants':variants['items']},True,1700) if not (out/'utterance_review.json').exists() else load(out/'utterance_review.json')
    save(out/'utterance_review.json',review,'改写语义复核：通过才采用，拒绝项回用冻结原句，不修改独立预期。')
    texts={x['id']:x['utterance'] for x in variants['items']}
    for x in tasks:
        x['utterance']=texts[x['id']] if x['id'] in review['accepted_ids'] else x['canonical']
        x['utterance_source']='deepseek_paraphrase' if x['id'] in review['accepted_ids'] else 'frozen_canonical'
    save(DATA/'tasks.json',tasks,'最终25题：题面改写经复核，独立类别、事件与状态预期仍来自云端调用前的人工蓝图。在线输入时剔除评分字段。')
    save(DATA/'manifest.json',{'time':stamp(),'tasks':25,'categories':{c:5 for c in 'abcde'},'rules':len(accepted),
                             'paraphrases_adopted':len(review['accepted_ids']),
                             'files':{p.name:digest(p) for p in DATA.glob('*.json') if p.name!='manifest.json'},
                             'paper_doi':'10.1109/ACCESS.2025.3634621','training':False},'材料构建完成后的冻结清单。全部模型运行仍在后续阶段进行，本清单不记录任何预期成绩。')
    print('FROZEN',len(tasks),'rules',len(accepted),flush=True)


if __name__=='__main__':
    main()
