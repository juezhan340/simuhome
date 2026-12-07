"""中文：三个本地LLM角色、固定宿主编排与共享记忆；不读取测试预期。"""
from copy import deepcopy
from common import chat, load, DATA
from runtime import matching_rules, execute, compile_plan
from schemas import FLAT, HANDLER, AGENT, CONTROLLER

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

RULE = 'rule仅decision=rule时为对象，恰含room/event_field/event_value/target_room/kind/field/value七字段：触发房间、传感器字段、触发值、目标房间、目标类别、动作字段、动作值；其他decision时null。'
PREF = 'preference仅decision=remember时为对象，恰含room/field/value三字段：原句房间、brightness、原句整数值；其他decision时null。'
DECISION_FIELDS = '输出一个JSON，字段decision、reason（一句简短依据）、preference、rule、question（clarify时非空，其他为空）。' + PREF + RULE
PLAN_FIELDS = '另输出plan数组，每项恰含room/kind/field/value四字段，值必须来自真实要求和上下文。开=true，关=false，数值动作保留原整数。多个要求必须逐项列全。仅act时plan可非空。'
COMMAND_FIELDS = '另输出commands数组，每项恰含device/field/value三字段，device从目录选择。开=true，关=false。多个要求逐项列全。仅act时commands可非空。'


def solve(state, event, mode, folder):
    """中文：先更新环境观测，分支只按模式与真实事件决定，隐藏答案不参与执行。"""
    if event['source'] == 'sensor':
        state['world']['sensors'][event['room'] + '.' + event['field']] = event['value']
    if event.get('time'):
        state['world']['time'] = event['time']
    no_memory = mode == 'harmony_no_memory'
    memory = {'recent': [], 'preferences': {}, 'rules': [], 'pending': None} if no_memory else deepcopy(state['memory'])
    context = {'event': event, 'world': deepcopy(state['world']), 'memory': memory}
    prompts = load(DATA / 'prompts_v2.json')
    trace = {}
    if mode == 'flat':
        # 中文：单次模型直接输出最终命令；拿到相同家庭、记忆与能力契约，作为本次直接提示基线。
        instruction = prompts['flat'] + '\n' + DECISION_FIELDS + COMMAND_FIELDS
        context['final_instruction'] = instruction + '\n本轮原始消息：' + event['text']
        output = chat(folder, 'flat', CONTRACT + '\n' + instruction, context, max_tokens=650, schema=FLAT)
    else:
        # 中文：Handler只解释上下文，不允许先替Agent给出动作参数。
        instruction = prompts['handler'] + '\n只输出urgency、situation、request、needs_clarification四字段。不要生成动作或命令。request必须保留用户要求，不补信息。'
        context['final_instruction'] = instruction + '\n本轮原始消息：' + event['text']
        handler = chat(folder, 'handler', CONTRACT + '\n' + instruction, context, max_tokens=210, schema=HANDLER)
        trace['handler'] = handler
        related = matching_rules(memory, event)
        instruction = prompts['agent'] + '\n' + DECISION_FIELDS + PLAN_FIELDS
        planner_input = {'interpretation': handler, 'world': state['world'], 'memory': memory, 'matched_rules': related,
                         'event': event, 'final_instruction': instruction + '\n本轮原始消息：' + event['text']}
        plan = chat(folder, 'agent', CONTRACT + '\n' + instruction, planner_input, max_tokens=650, schema=AGENT)
        trace['agent'] = plan
        # 中文：Controller仍真实调用同一模型；公开目录供其绑定实体，宿主随后验证输出，不替它改正确答案。
        instruction = prompts['controller'] + '\n只输出commands字段，数组每项恰含device/field/value。空plan必须输出空数组。不要复述reason或其他字段。'
        control = chat(folder, 'controller', instruction,
                       {'devices': [{'id': key, 'room': val['room'], 'kind': val['kind'], 'fields': val['fields']} for key, val in state['world']['devices'].items()],
                        'decision': plan.get('decision'), 'plan': plan.get('plan', []), 'final_instruction': instruction}, max_tokens=400, schema=CONTROLLER)
        trace['controller'] = control
        # 中文：决定类型控制写入通道；记偏好、存规则、澄清、忽略均不进入设备动作通道。
        device_plan = plan.get('plan', []) if plan.get('decision') == 'act' else []
        bound = compile_plan(state['world'], device_plan)
        # 中文：规则解析只忠实绑定上游计划，修复Controller改写或照抄；计划本身答错仍按错执行并计失败。
        trace['binding_postprocess'] = {'raw_commands': control.get('commands'), 'compiled_commands': bound,
                                        'repaired': control.get('commands') != bound,
                                        'decision_gate': plan.get('decision') != 'act' and bool(plan.get('plan'))}
        output = {key: plan.get(key) for key in ['decision', 'reason', 'preference', 'rule', 'question']}
        output['commands'] = bound
    result = execute(state, output, event)
    # 中文：简版执行摘要由宿主结构化回写，保留原事件、模型依据和实际执行结果，最多四轮。
    if not no_memory:
        state['memory']['recent'].append({'event': deepcopy(event), 'reason': output.get('reason'), 'execution': result})
        state['memory']['recent'] = state['memory']['recent'][-4:]
    return {'trace': trace, 'output': output, 'execution': result}
