"""中文：按CIDER模板分解、确定性五类路由、RDF检索、候选生成、规则过滤和小模型选优。"""
from pathlib import Path
from common import chat,save
from ontology import Knowledge,raw_intent,execute

TAXONOMY='''请解析用户原句并只填JSON模板，不直接输出分类字母：
{"is_query":false,"goal_driven":false,"context_required":false,"target_explicit":false,"action_explicit":true,"target_types":[],"room":null,"goal":"原意概括"}。
所有前5项必须是布尔。target_types仅从给定设备类型中选，可填写推断的候选类型；target_explicit只看原句有没有明确设备类别。
is_query=主要询问当前状态。goal_driven=高层场景/舒适/闷热/看护等目标，需考虑多设备，优先于位置词。
context_required=句子明确依赖这里/所在房间/上次/平时/今天早上等特定位置、历史或偏好。单纯“它”省略设备属于action_specific，不因此把context_required设true。
“空调到23度”是目标明确；“亮一点/打开它”是动作明确但目标类型省略；“这里的灯/按上次”是上下文依赖；“有点闷/观影环境”是高层目标。
room从living客厅、bedroom卧室、study书房、hall入口中选；没有明确房间时可用当前用户位置。不要输出计划。'''
TAXONOMY+='\n具体房间名如客厅、卧室、入口本身不构成context_required。“它”的指代不是d类的特定上下文。设备有明确字段要求时，不因“喜欢”就判断为高层goal_driven。goal_driven只用于高层环境或场景目标。入口门属于lock。'


def object_schema(properties):
    """中文：在解码层约束公开JSON接口，不替小模型填写语义判断或动作参数。"""
    return {'type':'object','properties':properties,'required':list(properties),'additionalProperties':False}


def intent_schema():
    """中文：只约束模板字段、布尔类型与家庭已注册的类型和房间词表。"""
    props={key:{'type':'boolean'} for key in ['is_query','goal_driven','context_required','target_explicit','action_explicit']}
    props.update(target_types={'type':'array','items':{'type':'string','enum':['light','ac','heater','window','blind','tv','purifier','camera','lock','sensor']},'maxItems':10},
                 room={'enum':['living','bedroom','study','hall',None]},goal={'type':'string'})
    return object_schema(props)


def plan_schema(world,count):
    """中文：强制候选数、动作字段和已存在实体名，合法性与需求正确性仍要在后面检查。"""
    common={'device':{'type':'string','enum':list(world['devices'])},'field':{'type':'string'}}
    set_action=object_schema({**common,'op':{'const':'set'},'value':{'type':['boolean','number']}})
    get_action=object_schema({**common,'op':{'const':'get'}})
    plan=object_schema({'actions':{'type':'array','items':{'oneOf':[set_action,get_action]},'minItems':1,'maxItems':8}})
    return object_schema({'plans':{'type':'array','items':plan,'minItems':count,'maxItems':count}})

PLAN='''你是本地家庭设备规划器。输入包含用户需求、当前设备状态、能力及可选知识图谱证据。严格只输出JSON {"plans":[{"actions":[...]}]}。
每个动作仅为 {"device":"完整设备ID","op":"set","field":"字段","value":合法值} 或 {"device":"完整设备ID","op":"get","field":"字段"}。
查询只能get且不得set。设置参数仅修改列出的字段，不自动开机。布尔必须true/false，数值不能字符串。
先识别用户实际目标，遵守偏好/历史和环境，不复制示例数值。高层目标要考虑协调动作，避免无关设备或多余字段。
规则prohibit的atoms在同房间同时为真时禁止，每一步后的状态都必须合法，例如先关闭相冲突设备再开启目标。
recommend为可选协同参考。结合给定环境、用户偏好和设备能力推断动作，若具名场景在preferences中有配置则使用该配置。未提供偏好时不要编造其具体值。
一份计划最多8步。按输入candidate_count输出对应数量的候选，候选可以采取不同合法途径；不得包含解释或给自己打分。'''


def category(intent):
    """中文：只依据小模型填的结构字段确定类别，不读取题面隐藏标签。"""
    required={'is_query','goal_driven','context_required','target_explicit','action_explicit','target_types','room','goal'}
    assert set(intent)==required
    for k in ['is_query','goal_driven','context_required','target_explicit','action_explicit']:assert type(intent[k]) is bool
    assert isinstance(intent['target_types'],list) and isinstance(intent['goal'],str)
    assert intent['room'] in ['living','bedroom','study','hall',None]
    if intent['is_query']:return 'e'
    if intent['goal_driven']:return 'c'
    if intent['context_required']:return 'd'
    if intent['target_explicit']:return 'a'
    return 'b'


def solve(world,rules,question,mode,folder,label):
    """中文：在线只访问本地模型；保存检索与所有候选，评分在调用结束后单独进行。"""
    folder=Path(folder);record={'mode':mode,'question':question}
    graph=Knowledge(world,rules) if mode!='no_kg' else None
    if mode=='single_step_rag':
        intent=raw_intent(question,world);cat=None
    else:
        catalogue=[{'id':d['id'],'type':d['type'],'room':d['room']} for d in world['devices'].values()]
        intent=chat(folder,label+'_parse',TAXONOMY,{'utterance':question,'user_context':world['user'],'devices':catalogue},max_tokens=450,schema=intent_schema())
        cat=category(intent)
        save(folder/'classification.json',{'intent':intent,'predicted_category':cat},'语义模板及确定性类别单独保存；后续规划失败时不丢失分类结果。')
        assert all(t in {d['type'] for d in world['devices'].values()} for t in intent['target_types'])
    knowledge=mode!='no_kg'
    if knowledge:
        evidence=graph.retrieve(intent,question,True)
    else:
        # 中文：消融直接给同房间扁平设备目录，不遍历本体、不提供偏好或常识规则。
        room=intent.get('room') or world['user']['room']
        evidence={'devices':[d for d in world['devices'].values() if d['room']==room],
                  'context':{'user':world['user'],'environment':world['environment']},'rules':[],
                  'retrieval':{'hops':0,'knowledge_enabled':False,'mode':'flat_device_catalogue','room':room}}
    save(folder/'evidence.json',{'intent':intent,'predicted_category':cat,'evidence':evidence},'只含在线可见的结构解析、实际RDF子图证据和检索统计，不含题目独立预期。')
    count=1 if mode=='single_step_rag' or cat in ['a','e'] else 2
    response=chat(folder,label+'_plans',PLAN,{'utterance':question,'intent':intent,'evidence':evidence,'candidate_count':count},max_tokens=1500,schema=plan_schema(world,count))
    plans=response['plans'];assert isinstance(plans,list) and 1<=len(plans)<=2
    validations=[execute(world,p,rules if knowledge else []) for p in plans]
    valid=[i for i,v in enumerate(validations) if v['valid']]
    record.update(intent=intent,predicted_category=cat,evidence=evidence,plans=plans,candidates=validations,selected_index=None,result=None)
    if len(valid)==1:chosen=valid[0]
    elif valid:
        scored=chat(folder,label+'_select',
            '你是CIDER计划选择器。只输出JSON {"selected_index":整数,"reason":"简短理由"}。只能从给定合法候选编号中选，优先满足原需求与个性化设置、环境、节能；不要修改动作，不要重复结论。',
            {'utterance':question,'context':evidence['context'],'valid_plans':[{'index':i,'plan':plans[i]} for i in valid]},max_tokens=250,
            schema=object_schema({'selected_index':{'type':'integer','enum':valid},'reason':{'type':'string'}}))
        chosen=scored['selected_index'];assert type(chosen) is int and chosen in valid
        record['selection']=scored
    else:
        save(folder/'pipeline.json',record,'全部候选被公开接口或知识规则拒绝；独立评分尚未参与，失败保留。')
        return record
    record['selected_index']=chosen
    # 中文：候选试执行均在副本中，选定后再执行一次并作为唯一实际提交状态。
    record['result']=execute(world,plans[chosen],rules if knowledge else [])
    save(folder/'pipeline.json',record,'实际五类路由、子图、候选、过滤、选择及执行记录。no_kg消融关闭知识规则和偏好，仍保留基础能力检查。')
    return record
