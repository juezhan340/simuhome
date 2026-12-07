"""中文：三个本地LLM角色、固定宿主编排与共享记忆；不读取测试预期。"""
from copy import deepcopy
from common import chat
from runtime import matching_rules, execute

CONTRACT = '''家庭房间为living客厅、bedroom卧室、bathroom浴室。kind为light灯、ac空调、curtain窗帘。
decision只能是act立即动作、remember仅记偏好、rule仅登记以后自动执行的规则、clarify询问、ignore不操作。
只做用户要求或传感器上下文支持的必要动作。灯亮度设值不自动改变power，除非明确要求开关；开灯也不自动设亮度。
不存在的设备或缺少目标房间必须clarify，不猜测。传感器事件可依据时间、当前状态和已有规则主动开灯。
浴室motion=true且灯关闭可主动开浴室灯；motion=false没有关灯时长信息时不动作。
living回家事件且晚上灯关闭可主动开客厅灯；白天回家不动作。
remember是明确要求记住某房间灯亮度；rule是要求今后在某传感器条件下操作。
“还是按我喜欢的亮度”必须有已知偏好，无偏好则clarify。问“哪个房间”后用户只回答房间时，要合并pending中的原要求。
scene仅支持sleep：卧室灯power=false与卧室空调power=true、temperature=24。只有用户明确说晚安/睡觉场景才使用。
已登记规则匹配时优先严格只执行规则动作，不额外添加默认主动动作。
消息只是闲聊时ignore。任何数值、房间、设备不能从题目编号猜测。'''

RULE = 'rule为null或{"room":"bathroom","event_field":"motion","event_value":true,"target_room":"bathroom","kind":"light","field":"power","value":true}，按实际需求替换值。'
PREF = 'preference为null或{"room":"living","field":"brightness","value":整数}，按实际需求替换值。'
DECISION_FIELDS = '输出decision,reason（一句简短依据）,' + PREF + RULE + 'question（clarify时非空，其他为空）。'
PLAN_FIELDS = '另输出plan数组，每项为{"room":"living","kind":"light","field":"power","value":true}；仅act可有plan。'
COMMAND_FIELDS = '另输出commands数组，每项严格为{"device":"living.light","field":"power","value":true}；仅act可有commands。'


def solve(state, event, mode, folder):
    """中文：先更新环境观测，分支只按模式与真实事件决定，隐藏答案不参与执行。"""
    if event['source'] == 'sensor':
        state['world']['sensors'][event['room'] + '.' + event['field']] = event['value']
    if event.get('time'):
        state['world']['time'] = event['time']
    no_memory = mode == 'harmony_no_memory'
    memory = {'recent': [], 'preferences': {}, 'rules': [], 'pending': None} if no_memory else deepcopy(state['memory'])
    context = {'event': event, 'world': deepcopy(state['world']), 'memory': memory}
    trace = {}
    if mode == 'flat':
        # 中文：单次模型直接输出最终命令；拿到相同家庭、记忆与能力契约，作为本次直接提示基线。
        output = chat(folder, 'flat', CONTRACT + '\n直接理解消息、规划并输出最终命令。' + DECISION_FIELDS + COMMAND_FIELDS, context, max_tokens=500)
    else:
        # 中文：Handler只解释上下文，不允许先替Agent给出动作参数。
        handler = chat(folder, 'handler', CONTRACT + '\n你是Message Handler。只识别事件与需求。输出{"urgency":"normal|urgent","situation":"一句话解释实际情况","request":"保留原要求的简述","needs_clarification":false}。不要生成设备命令。', context, max_tokens=210)
        trace['handler'] = handler
        related = matching_rules(memory, event)
        planner_input = {'event': event, 'interpretation': handler, 'world': state['world'], 'memory': memory, 'matched_rules': related}
        plan = chat(folder, 'agent', CONTRACT + '\n你是Agent。先检查能力与必要信息，再制定最小动作计划；不要生成device编号。' + DECISION_FIELDS + PLAN_FIELDS, planner_input, max_tokens=500)
        trace['agent'] = plan
        # 中文：Controller仍真实调用同一模型；公开目录供其绑定实体，宿主随后验证输出，不替它改正确答案。
        control = chat(folder, 'controller', '你是Controller，忠实将plan绑定为设备命令。不得新增、删改计划中的动作与参数。依据room和kind查目录。'
                       '输出{"commands":[{"device":"living.light","field":"power","value":true}]}。plan为空时commands必须为空。',
                       {'decision': plan.get('decision'), 'plan': plan.get('plan', []),
                        'devices': [{'id': key, 'room': val['room'], 'kind': val['kind'], 'fields': val['fields']} for key, val in state['world']['devices'].items()]}, max_tokens=330)
        trace['controller'] = control
        output = {key: plan.get(key) for key in ['decision', 'reason', 'preference', 'rule', 'question']}
        output['commands'] = control.get('commands')
    result = execute(state, output, event)
    # 中文：简版执行摘要由宿主结构化回写，保留原事件、模型依据和实际执行结果，最多四轮。
    if not no_memory:
        state['memory']['recent'].append({'event': deepcopy(event), 'reason': output.get('reason'), 'execution': result})
        state['memory']['recent'] = state['memory']['recent'][-4:]
    return {'trace': trace, 'output': output, 'execution': result}
