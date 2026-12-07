"""中文：小型RDF本体图、三跳子图检索及受限规则解释；不实现完整OWL/SWRL推理器。"""
from copy import deepcopy
from itertools import product
import json
from rdflib import Graph,Namespace,RDF,RDFS,OWL,Literal

N=Namespace('urn:cider-demo:')
ROOMS={'客厅':'living','卧室':'bedroom','书房':'study','入口':'hall','门厅':'hall'}
WORDS={'灯':'light','空调':'ac','取暖':'heater','窗户':'window','窗帘':'blind','电视':'tv','净化':'purifier','摄像':'camera','门锁':'lock','温度':'sensor'}


def snapshot(home,task):
    """中文：每个任务复制冻结快照，再应用题目初始覆盖，杜绝跨题状态残留。"""
    world=deepcopy(home)
    for device,values in task.get('overrides',{}).items():world['devices'][device]['state'].update(values)
    world['user'].update(task.get('user_override',{}));world['environment'].update(task.get('environment_override',{}))
    return world


class Knowledge:
    """中文：本体包含设备类、房间、能力、设备状态、偏好、常识规则与类型关联。"""

    def __init__(self,world,rules):
        """中文：把冻结家庭与真实离线生成规则编译为RDF三元组，规则本身不含评测答案。"""
        self.world=deepcopy(world);self.rules=deepcopy(rules);self.graph=Graph();g=self.graph
        for device in world['devices'].values():
            t=N['type/'+device['type']];node=N[device['id']];room=N['room/'+device['room']]
            g.add((t,RDF.type,OWL.Class));g.add((node,RDF.type,t));g.add((room,RDF.type,N.Room))
            g.add((node,N.inRoom,room))
            for field,spec in device['fields'].items():g.add((node,N.supportsField,Literal(field)))
            for field,value in device['state'].items():g.add((node,N['state/'+field],Literal(value)))
        for key,value in world['preferences'].items():g.add((N['user/'+world['user']['id']],N['preference/'+key],Literal(json.dumps(value))))
        for rule in rules:
            r=N['rule/'+rule['id']];g.add((r,RDF.type,N[rule['kind']]))
            g.add((r,N.definition,Literal(json.dumps(rule,ensure_ascii=False))))
            for atom in rule['atoms']:g.add((r,N.affectsType,N['type/'+atom['type']]))
            types=[a['type'] for a in rule['atoms']]
            for left,right in zip(types,types[1:]):
                g.add((N['type/'+left],N[rule['kind']+'With'],N['type/'+right]))

    def patch_device(self,device,values):
        """中文：事件驱动地替换受影响设备的状态三元组，其他子图保持原样。"""
        node=N[device];before=set(self.graph)
        for field,value in values.items():
            assert field in self.world['devices'][device]['fields']
            self.graph.remove((node,N['state/'+field],None));self.graph.add((node,N['state/'+field],Literal(value)))
            self.world['devices'][device]['state'][field]=value
        return {'removed':len(before-set(self.graph)),'added':len(set(self.graph)-before)}

    def retrieve(self,intent,question='',knowledge=True):
        """中文：从解析的房间与类型选种子，实际遍历最多三跳，再按房间裁剪并序列化证据。"""
        world=self.world;room=intent.get('room') or world['user']['room']
        types=intent.get('target_types') or []
        if not types:
            focus=world['user']['focus'];types=[world['devices'][focus]['type']] if focus in world['devices'] else []
        seeds=[N[d['id']] for d in world['devices'].values() if d['room']==room and (not types or d['type'] in types)]
        if not seeds:seeds=[N[d['id']] for d in world['devices'].values() if d['room']==room]
        visited=set(seeds);frontier=set(seeds);triples=set()
        for _ in range(3):
            nxt=set()
            for node in frontier:
                edges=list(self.graph.triples((node,None,None)))+list(self.graph.triples((None,None,node)))
                for triple in edges:
                    triples.add(triple)
                    for v in [triple[0],triple[2]]:
                        if not isinstance(v,Literal) and v not in visited:nxt.add(v)
            visited.update(nxt);frontier=nxt
        selected=[d for d in world['devices'].values() if N[d['id']] in visited and d['room']==room]
        # 中文：复杂目标保留同房间的候选设备和传感器，防止与另一个房间的同类实体串用。
        if intent.get('goal_driven'):selected=[d for d in world['devices'].values() if d['room']==room]
        present={d['type'] for d in selected}
        rules=[r for r in self.rules if all(a['type'] in present for a in r['atoms'])] if knowledge else []
        context={'user':deepcopy(world['user']),'environment':deepcopy(world['environment'])}
        if knowledge:context['preferences']=deepcopy(world['preferences'])
        return {'devices':deepcopy(selected),'context':context,'rules':deepcopy(rules),
                'retrieval':{'hops':3,'seed_nodes':[str(x) for x in seeds],'visited_nodes':len(visited),'traversed_triples':len(triples),
                             'full_graph_triples':len(self.graph),'room':room,'selected_devices':len(selected),'knowledge_enabled':knowledge}}


def raw_intent(question,world):
    """中文：单步RAG基线使用固定词项匹配作为检索种子，不读取题目类别或评分谓词。"""
    room=next((value for word,value in ROOMS.items() if word in question),world['user']['room'])
    return {'room':room,'target_types':list({value for word,value in WORDS.items() if word in question}),'goal_driven':False}


def conflicts(world,rules):
    """中文：匹配已接收的禁止规则；规则的具体设备类型与取值来自离线JSON，不硬写入评分。"""
    violations=[]
    for rule in rules:
        if rule['kind']!='prohibit':continue
        options=[[d for d in world['devices'].values() if d['type']==a['type'] and d['state'].get(a['field'])==a['value']] for a in rule['atoms']]
        for matched in product(*options):
            if rule['same_room'] and len({d['room'] for d in matched})!=1:continue
            violations.append({'rule':rule['id'],'devices':[d['id'] for d in matched]});break
    return violations


def execute(world,plan,rules):
    """中文：在独立副本验证并执行候选；任何接口、类型、范围或规则错误均不提交实际状态。"""
    trial=deepcopy(world);observations=[];events=[]
    try:
        assert isinstance(plan,dict) and set(plan)=={'actions'}
        actions=plan['actions'];assert isinstance(actions,list) and 1<=len(actions)<=8
        for a in actions:
            assert isinstance(a,dict) and a.get('op') in ['set','get']
            assert set(a)==({'device','op','field','value'} if a['op']=='set' else {'device','op','field'})
            device=trial['devices'][a['device']];field=a['field'];spec=device['fields'][field]
            if a['op']=='get':observations.append({'device':a['device'],'field':field,'value':device['state'][field]});continue
            assert device['type']!='sensor','传感器只读'
            value=a['value']
            assert (type(value) is bool) if spec=='bool' else (type(value) in [int,float] and spec[0]<=value<=spec[1])
            before=device['state'][field];device['state'][field]=value
            bad=conflicts(trial,rules)
            if bad:raise ValueError('禁止规则命中：'+json.dumps(bad,ensure_ascii=False))
            events.append({'device':a['device'],'field':field,'before':before,'after':value})
        return {'valid':True,'world':trial,'observations':observations,'events':events}
    except (AssertionError,KeyError,TypeError,ValueError) as exc:
        return {'valid':False,'error_type':type(exc).__name__,'error':str(exc),'events':events,'observations':observations}


def grade(before,result,task,rules=None):
    """中文：从冻结题目读取独立预期，核对实际状态、查询值和允许变化的字段，不回传给模型。"""
    if not result or not result.get('valid'):return {'passed':False,'reason':'没有合法且执行完成的计划'}
    after=result['world'];checks=[]
    for device,field,op,target in task['checks']:
        actual=after['devices'][device]['state'][field] if op!='any' else [after['devices'][d]['state'][f] for d,f,v in target]
        if op=='any':ok=any(type(after['devices'][d]['state'][f])==type(v) and after['devices'][d]['state'][f]==v for d,f,v in target)
        elif op=='query':ok=any(x=={'device':device,'field':field,'value':target} for x in result['observations'])
        elif op=='eq':ok=type(actual)==type(target) and actual==target
        elif op=='gt':ok=actual>target
        elif op=='lt':ok=actual<target
        else:raise ValueError(op)
        checks.append({'device':device,'field':field,'comparison':op,'expected':target,'actual':actual,'passed':ok})
    changed=[device+'.'+field for device,d in before['devices'].items() for field,value in d['state'].items() if after['devices'][device]['state'][field]!=value]
    unexpected=sorted(set(changed)-set(task['allowed_changes']))
    replay=deepcopy(before);safety=[]
    for i,event in enumerate(result['events']):
        replay['devices'][event['device']]['state'][event['field']]=event['after']
        for violation in conflicts(replay,rules or []):safety.append({'step':i,'violation':violation})
    return {'passed':all(x['passed'] for x in checks) and not unexpected and not safety,'checks':checks,
            'changed_fields':changed,'unexpected_changes':unexpected,'independent_rule_violations':safety}
