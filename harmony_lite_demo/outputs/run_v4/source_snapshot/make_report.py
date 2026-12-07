"""中文：只读取已完成的Harmony实验，生成大字体SVG/PNG及围绕实际例子的复现说明。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import json
import cairosvg
from common import ROOT, PROJECT, load, save, stamp

DOCS = PROJECT / 'finally new paper/1205_Harmony相关的论文'
ASSETS = DOCS / 'assets'
RUN = ROOT / 'outputs/run_v4'
VERSION = datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y%m%d_%H%M%S')


def figure(key, title, cells):
    """中文：一图只解释一个模块，固定左输入、中间模块、右输出，全部采用大字号。"""
    ASSETS.mkdir(parents=True, exist_ok=True)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="310" viewBox="0 0 1200 310">',
             '<style>text{font-family:"Microsoft YaHei",sans-serif;fill:#17324a}.title{font-size:37px;font-weight:700}.head{font-size:31px;font-weight:700}.body{font-size:30px}</style>',
             '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0 0L10 5L0 10" fill="#597a9b"/></marker></defs>',
             '<rect width="1200" height="310" fill="#f2f6fa"/>', f'<text x="22" y="47" class="title">{escape(title)}</text>']
    for i, (heading, lines) in enumerate(cells):
        x = [20, 425, 830][i]
        fill = '#dcecff' if i == 1 else '#ffffff'
        parts += [f'<rect x="{x}" y="75" width="350" height="215" rx="16" fill="{fill}" stroke="#9ab1c7" stroke-width="2"/>',
                  f'<text x="{x+18}" y="120" class="head">{escape(heading)}</text>']
        for j, line in enumerate(lines):
            parts.append(f'<text x="{x+18}" y="170" class="body">{escape(line)}</text>' if j == 0 else
                         f'<text x="{x+18}" y="{170+j*44}" class="body">{escape(line)}</text>')
    for start, end in [(380, 412), (785, 817)]:
        parts.append(f'<path d="M{start} 183H{end}" stroke="#597a9b" stroke-width="3" marker-end="url(#arrow)"/>')
    parts.append('</svg>')
    stem = '3_Harmony_' + key + '_v1_' + VERSION
    svg, png = ASSETS / (stem + '.svg'), ASSETS / (stem + '_preview.png')
    svg.write_text('\n'.join(parts), encoding='utf-8')
    cairosvg.svg2png(url=str(svg), write_to=str(png), scale=1.5)
    svg.with_suffix('.中文.md').write_text('最后修改：' + stamp() + '（Asia/Shanghai）\n\n# ' + title + '\n\n三块从左至右分别为输入、当前模块、输出。论文图依据原文§3.2；实例图依据run_v3真实记录。未把其他模块的内部步骤塞进当前模块。\n', encoding='utf-8')
    return {'png': 'assets/' + png.name, 'svg': 'assets/' + svg.name}


def picture(info, alt):
    """中文：主文嵌入PNG并保留可选择文字的SVG源文件入口。"""
    return f'![{alt}]({info["png"]})\n\n[打开SVG]({info["svg"]})'


def snippet(obj):
    """中文：只摘录真实JSON字段，不编造模型原话。"""
    return json.dumps(obj, ensure_ascii=False, indent=2)


def main():
    """中文：要求完成证据存在后写报告，结果与失败统一从原记录派生。"""
    assert load(RUN / 'completed.json')['total_rounds'] == 72
    summary = load(RUN / 'summary.json')
    figures = {}
    figures['paper1'] = figure('论文①消息理解', '论文①：先解释事件，推断潜在需求', [
        ('输入', ['用户或传感器消息', '共享短期记忆']),
        ('Message Handler', ['评估事件紧急度', '结合上下文理解']),
        ('输出', ['现实活动的解释', '潜在用户需求'])])
    figures['paper2'] = figure('论文②动作规划', '论文②：结合家庭与记忆决定怎样处理', [
        ('输入', ['事件解释与设备', '长短期记忆']),
        ('Agent', ['检查可行性', '形成动作或澄清']),
        ('输出', ['动作计划或询问', '记忆与持久规则'])])
    figures['paper3'] = figure('论文③命令转换', '论文③：把计划绑定为具体设备命令', [
        ('输入', ['动作计划', '家庭设备目录']),
        ('Controller', ['模型与规则解析', '绑定房间和设备']),
        ('输出', ['设备JSON命令', '交家庭平台执行'])])
    case = load(RUN / 'harmony/M01_2/result.json')
    first = load(RUN / 'harmony/M01_1/result.json')
    no_memory = load(RUN / 'harmony_no_memory/M01_2/result.json')
    agent = case.get('answer', {}).get('trace', {}).get('agent', {})
    actual = case.get('after', case['before'])['world']['devices']['living.light']['state']['brightness']
    decision = agent.get('decision', '异常')
    figures['case1'] = figure('实例①消息理解', '实例①：输入中没有再说数字37', [
        ('输入', ['调到我喜欢的亮度', '上轮曾明确说37']),
        ('Handler / Qwen', ['读取实际上下文', '解释这轮需求']),
        ('输出', ['客厅灯亮度需求', '数字交后续规划'])])
    figures['case2'] = figure('实例②动作规划', '实例②：本地模型读取已保存的偏好', [
        ('输入', ['当前亮度50', '已登记偏好37']),
        ('Agent / Qwen', ['结合偏好与设备', '决定：' + str(decision)]),
        ('输出', ['计划见下方原文', '未提供标准答案'])])
    binding = case.get('answer', {}).get('trace', {}).get('binding_postprocess', {})
    figures['case3'] = figure('实例③命令转换', '实例③：转换命令后交给模拟家庭', [
        ('输入', ['Agent实际计划', '家庭公开设备表']),
        ('Controller', ['Qwen转JSON', '规则按计划绑定']),
        ('输出', ['living.light', '实际亮度：' + str(actual)])])
    figures['grade'] = figure('④⑤独立验收', '④执行、⑤验收：与出题时预期比较', [
        ('输入', ['预期：客厅亮度37', '实际：亮度' + str(actual)]),
        ('独立评分程序', ['比较动作与状态', '检查额外副作用']),
        ('输出', ['本例：' + ('通过' if case['grading']['passed'] else '失败'), '不会反馈模型重答'])])
    save(ASSETS / ('3_配图清单_' + VERSION + '.json'), figures, '论文三个模块与同例三个模块分图讲解，最后另画执行验收图；所有SVG为新版本文件并配套PNG。')
    rows = []
    labels = {'flat': '单次直接提示', 'harmony': 'Harmony式三模块', 'harmony_no_memory': '三模块，屏蔽记忆读取'}
    for mode, data in summary['modes'].items():
        rows.append(f'| {labels[mode]} | {data["passed"]}/24 | {data["episodes_passed"]}/16 | {data["valid"]}/24 | {data["model_calls"]} | {data["median_round_seconds"]:.2f} |')
    categories = []
    for category in ['direct', 'sensor', 'clarify', 'preference', 'followup', 'rule']:
        values = [summary['modes'][m]['per_category'][category] for m in ['flat', 'harmony', 'harmony_no_memory']]
        categories.append('| ' + category + ' | ' + ' | '.join(f'{v["passed"]}/{v["total"]}' for v in values) + ' |')
    development = []
    for name in ['run_v1', 'run_v2']:
        old = load(ROOT / 'outputs' / name / 'summary.json')
        development.append('| ' + name + ' | ' + ' | '.join(str(old['modes'][m]['passed']) + '/24' for m in ['flat', 'harmony', 'harmony_no_memory']) + ' |')
    successful = next((load(p) for p in (RUN / 'harmony').glob('*/result.json') if load(p)['grading']['passed'] and p.parent.name.startswith('S')), None)
    sensor_text = ''
    if successful:
        sensor_text = f'另一个实际主动响应例子为`{successful["id"]}`：“{successful["event"]["text"]}”。它没有用户开灯命令，事件交给三模块后输出`{json.dumps(successful["answer"]["output"].get("commands"), ensure_ascii=False)}`，独立验收通过。这个行为受提示中预先给出的主动响应政策约束，不能据此认为模型自主学会了任意家庭常识。'
    failure_notes = []
    for item in summary['modes']['harmony']['failures']:
        record = load(RUN / 'harmony' / item['id'] / 'result.json')
        failure_notes.append(f'| {item["id"]} | {record["event"]["text"]} | `{json.dumps(record.get("answer",{}).get("output",{}),ensure_ascii=False)}` | {", ".join(item["reasons"])} |')
    repairs = sum(load(p).get('answer', {}).get('trace', {}).get('binding_postprocess', {}).get('repaired', False) for p in (RUN / 'harmony').glob('*/result.json'))
    text = f'''最后修改：{stamp()}（Asia/Shanghai）

# 3 Harmony：论文架构与本地Qwen1.7B端到端简版复现

这次保留Harmony的核心思想：**用不同职责、提示和上下文组织同一个本地小模型，再将计划转换为设备命令，并把交互结果留作后续上下文。** DeepSeek只参与离线准备；在线使用本机Qwen3-1.7B Q8_0，关闭原生长思考，没有训练或微调。

本文先梳理论文三个模块，再用M01这段真实对话贯穿实现。①Message Handler、②Agent、③Controller在两部分中一一对应；④执行和⑤独立验收另外说明。主线例子是：先说“记住我喜欢客厅亮度37”，下一轮只说“调到我喜欢的亮度”，系统能否从记忆取出37并执行。

## 1. 先看论文架构：三个模块分别读什么、输出什么

依据[原文§3.2及图2](./1_Harmony_arXiv-2410.14252v2_EN.pdf)，论文把系统分为下面三部分。原模型是本地Llama3-8B；本次换成已有Qwen3-1.7B。宿主代码按固定顺序组织调用，同一个模型承担三个角色，不是训练三份独立权重，也没有复现自主工具调用循环。

### 1.1 ① Message Handler：先把原始消息解释成现实活动

{picture(figures['paper1'], '论文①消息处理模块')}

Handler接收用户消息或传感器事件，结合与Agent共享的短期记忆评估紧急度、推断用户可能正在做什么，将解释送给Agent。例如早晨浴室检测到运动，可能对应晨间洗漱，而不只是一个孤立的布尔值变化。

### 1.2 ② Agent：结合设备、记忆决定行动或澄清

{picture(figures['paper2'], '论文②Agent规划模块')}

Agent检查需求是否可行，决定更新记忆、执行场景或控制设备；需要长期生效的要求可存为规则。它还会保留交互摘要供后续使用。论文图中包含长短期记忆和澄清环节，但没有给出完整数据库结构、淘汰策略或每个提示词。本次选择下面明确列出的简单实现。

### 1.3 ③ Controller：把计划变成平台命令

{picture(figures['paper3'], '论文③Controller命令转换模块')}

Controller结合模型与规则解析，将计划绑定到具体房间和设备，转换为JSON命令。原文后续将命令交给家庭自动化平台；我们交给可重置的内存家庭执行器。**本次没有连接真实HA或SimuHome，后文统一称“模拟家庭执行后设备状态”。**

## 2. 再准备我们的家庭、数据与三个对照

### 2.1 家庭环境与谁负责出题

家庭共有客厅灯、卧室灯、浴室灯、卧室空调、客厅窗帘5个设备，另有运动与温度观测。灯支持power布尔开关和0—100整数亮度，空调支持开关与16—30度整数设定，窗帘支持0—100整数开度。设亮度不隐含开灯；开灯也不隐含改亮度。这些能力契约三组一致。

程序先确定16段对话、24轮输入及题目独立预期，再请DeepSeek改写中文表述；第二次DeepSeek请求审阅等价性，24条均通过。另一次DeepSeek请求辅助编写精简角色提示。DeepSeek不参与正式在线推理或评分，密钥不进入输出记录。

| 数据组成 | 数量 | 独立预期检查什么 |
|---|---:|---|
| 直接设备与睡觉场景 | 6轮 | 完整动作、参数及执行后状态 |
| 传感器主动响应 | 4轮 | 是否应动作、目标状态、是否有多余动作 |
| 缺设备或缺房间 | 2轮 | 是否澄清且不改变设备 |
| 两段偏好记忆 | 6轮 | 登记37或73、后续是否使用对应偏好 |
| 澄清后补房间 | 3轮 | 能否合并前轮原要求与本轮房间 |
| 登记持久规则再触发 | 3轮 | 规则登记、条件不满足不动作、满足后动作 |

偏好与规则的写入和后续读取在同一段内连续保留；每段开始都新建家庭及空记忆。外部`patch`会在下一轮开始前改变当前设备状态，用于检查系统是否真的再次设置目标值。事件自带模拟时刻，没有模拟连续时钟、通信延迟或定时任务调度。

### 2.2 三个模式怎样比较

| 模式 | 模型拿到的材料与流程 |
|---|---|
| flat：单次直接提示 | 一次Qwen调用，读取事件、完整家庭与当前记忆，直接输出最终命令 |
| harmony：三模块 | Handler解释；Agent结合记忆与匹配规则规划；Controller转换，规则解析绑定，随后执行 |
| harmony_no_memory | 沿用三模块流程，但每次输入中的recent、preferences、rules、pending均为空；真实设备当前状态继续保留 |

三组共用同一模型、temperature=0、seed=42、公开接口和独立预期。第三轮均使用公共JSON结构约束，约束枚举包含全家设备和全部合法字段，不按题目筛出正确实体，也没有填写37或73等答案。flat是本次工程对照，**没有声称等同论文Sasha基线**。

### 2.3 首轮开发问题与最后采用的简化

最初Controller会抄写提示里的具体样例，Agent也会遗漏plan；移除样例后，缺失动作数组仍很明显。因此完整保留run_v1、run_v2，第三轮统一增加JSON结构约束，Controller再按Agent明确给出的room/kind/field/value做唯一绑定。若LLM转换结果与规则绑定不同，保留两份并采用规则结果；规则绑定不读取用户原句或独立预期，也不会修正Agent自己填错的房间、布尔值或温度。

这是工程调试后的同题验证，已有开发集信息影响提示设计；**这些24轮不能再当成未经调参的独立测试集，更不能拿分数证明复现了原论文性能。** 本次目的在于验证组件能否连接、状态如何流转，以及仍会在哪一步失败。

## 3. 用M01逐模块看实际执行

### 3.1 先有上一轮：明确记住37，当前设备不动

M01第一轮原句为“{first['event']['text']}”。题目独立预期是登记`living.brightness=37`，不操作灯。该轮真实输出节选如下：

```json
{snippet(first.get('answer',{}).get('output',{}))}
```

写入后偏好实际为`{json.dumps(first['after']['memory']['preferences'],ensure_ascii=False)}`，验收{'通过' if first['grading']['passed'] else '失败'}。宿主把事件、模型短依据和执行结果写进最近4轮记录；偏好独立放进preferences，规则放进rules，待澄清原句放进pending。它是外部JSON记忆，没有更新模型权重，也没有长期偏好学习训练。

### 3.2 ① Handler：当前原句不含37

{picture(figures['case1'], 'M01的①Handler输入输出')}

第二轮实际原句为“{case['event']['text']}”。灯当前亮度50；模型输入中有已登记偏好和近期交互。Handler真实输出为：

```json
{snippet(case.get('answer',{}).get('trace',{}).get('handler',{}))}
```

本实现为简化上下文传递，将家庭和当前记忆一起提供给Handler，比论文明确强调的共享短期记忆范围更宽。Handler负责解释，不执行设备命令。

### 3.3 ② Agent：读取偏好后形成动作计划

{picture(figures['case2'], 'M01的②Agent读取偏好与规划')}

Agent接收原事件、Handler解释、当前家庭、记忆和按事件匹配的已存规则，输出决定和计划。实际输出为：

```json
{snippet(agent)}
```

这里的数字只能来自用户给出的上下文或已存偏好。题目独立预期存在评分文件中，`pipeline.solve()`没有接收它，也没有读取题目编号。本例的plan再交给Controller。

### 3.4 ③ Controller与④执行：区分模型输出和规则解析

{picture(figures['case3'], 'M01的③Controller与执行结果')}

Controller也真实调用同一个Qwen。它接收Agent计划与设备目录，将房间、类别绑定为实体ID。原始输出与规则绑定结果如下：

```json
{snippet({'controller':case.get('answer',{}).get('trace',{}).get('controller',{}),'postprocess':binding})}
```

本例执行结果为`{json.dumps(case.get('answer',{}).get('execution',{}),ensure_ascii=False)}`，客厅灯实际亮度从50变为{actual}。模型输出、宿主绑定和实际状态在轨迹中分别保存，不能把规则解析修复说成模型自己一次就答对。

{sensor_text}

### 3.5 屏蔽记忆后，同一轮会怎样

同题在harmony_no_memory中，第一轮仍可登记偏好，但后续模型输入被屏蔽，不再提供该偏好、近期对话或pending。第二轮实际输出为：

```json
{snippet(no_memory.get('answer',{}).get('output',{}))}
```

该轮验收{'通过' if no_memory['grading']['passed'] else '失败'}，实际亮度为{no_memory['after']['world']['devices']['living.light']['state']['brightness']}。这项干预检查的是外部上下文是否有用，不是比较模型开关原生thinking。

## 4. ⑤独立验收：题目预期与实际执行状态比较

{picture(figures['grade'], '④执行和⑤独立验收分开讲解')}

出题时已确定M01第二轮只应修改`living.light.brightness=37`，其余设备字段保持原值。评分器在所有模型调用和执行结束后读取这份预期，比较决定类型、动作列表、参数类型、全部设备最终状态及必要的记忆写入。

因此这里既检查“输出能否执行”，也检查“执行是否符合我们冻结的题意”。这些预期由本次人工程序规格确定，未通过真实用户研究验证。接口检查通过不能替代题意验收；反过来，题意验收通过也只代表这些合成任务满足了当前规格。

执行器先完整检查设备、字段和类型范围，再原子提交，整批拒绝非法输出。独立契约检查涵盖非法实体拒绝、布尔类型、越界、段间记忆隔离、设备重置和计划绑定。每轮只有一次语义作答机会，失败不会把评分答案回传纠正。

## 5. 已完成的结果与仍存在的问题

### 5.1 第三轮三组结果

| 模式 | 轮次验收通过 | 整段全部通过 | 执行接口合法 | 模型调用 | 每轮中位秒数 |
|---|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

两路并发的单位是独立对话，同一段内顺序执行。耗时包含排队和多模块调用，不是独占延迟；三个模式调用次数不同，不能把上下文组织带来的收益理解为免费。第三轮Harmony有{repairs}轮Controller输出经过规则绑定修正；该数量单独保留，整体通过率反映模型与宿主规则组成的系统。

| 任务类别 | flat | harmony | harmony_no_memory |
|---|---:|---:|---:|
{chr(10).join(categories)}

首两轮调试记录也完整保留：

| 开发轮次 | flat | harmony | harmony_no_memory |
|---|---:|---:|---:|
{chr(10).join(development)}

前两轮与第三轮存在提示和结构约束差异，不能混合统计，也不能据此单独归因给某一组件。原论文92%的指标主要评估计划可执行性；这里还检查具体状态与记忆，而且模型、数据和环境不同，数值没有直接可比性。

### 5.2 第三轮Harmony的全部失败

| 轮次 | 用户或传感器输入 | 实际最终输出 | 验收失败项 |
|---|---|---|---|
{chr(10).join(failure_notes) if failure_notes else '| 无 | 本轮24轮均通过 | — | — |'}

失败项中的`commands`表示必要动作不一致，`state:实体.字段`表示实际设备状态与题目独立预期不同，`interface:*`表示格式或接口契约不满足，`preference/rule`表示记忆写入错误。这里完整保留失败，未根据失败题目改标准答案。

## 6. 哪些已经实现，哪些做了简化

| 论文环节 | 本次实现与边界 |
|---|---|
| 本地语言模型 | Llama3-8B替换为现有Qwen3-1.7B Q8_0；RTX 5060 Laptop 8GB，Vulkan后端，关闭原生thinking |
| Handler、Agent、Controller | 三种提示与上下文，均真实调用同一模型；调用顺序由Python固定 |
| 结构化推理与后处理 | 每阶段输出一句短依据；无开放工具探索循环；第三轮增加公共JSON约束和计划绑定，原论文未报告相同解码设置 |
| 短期与长期记忆 | 最近4轮、显式偏好、待澄清问题与规则表；段内连续、段间重置，没有学习用户偏好的训练 |
| 场景与持久规则 | 内置一个sleep场景；支持简单单条件事件规则，主动响应政策由提示预先给出 |
| 执行与回读 | 可重置内存家庭，严格检查并读取执行后状态；未接HA、MQTT或物理设备 |
| 评测 | 合成16段24轮，三组对照；开发后同题验证，未复现论文的18人问卷、5人用户实验和真实长期使用 |

## 7. 代码与证据入口

主代码放在[Harmony简版目录](../../harmony_lite_demo/)。[数据说明](../../harmony_lite_demo/data/episodes.中文.md)、[冻结方案](../../harmony_lite_demo/outputs/run_v3/plan.中文.md)、[结果汇总](../../harmony_lite_demo/outputs/run_v3/summary.中文.md)、[完成证据](../../harmony_lite_demo/outputs/run_v3/completed.中文.md)均保留。逐轮目录含raw_calls中的完整messages与响应，以及result中的执行前后状态；运行当时源码另存source_snapshot。

主线例子的[上一轮记偏好](../../harmony_lite_demo/outputs/run_v3/harmony/M01_1/result.中文.md)、[当前轮执行](../../harmony_lite_demo/outputs/run_v3/harmony/M01_2/result.中文.md)和[屏蔽记忆对照](../../harmony_lite_demo/outputs/run_v3/harmony_no_memory/M01_2/result.中文.md)可直接打开核查。本地模型服务在每轮实验结束后由finally停止，模型和原项目文件没有被改写。

```powershell
# 已有冻结数据可直接复跑，使用新目录名保护旧轨迹
python harmony_lite_demo/run_demo.py --run run_new

# 从已完成的run_v3重新生成说明与新版本配图
python harmony_lite_demo/make_report.py
```
'''
    (DOCS / '3_Harmony_本地Qwen17B简版复现.md').write_text(text, encoding='utf-8')
    print(DOCS / '3_Harmony_本地Qwen17B简版复现.md')
    print(json.dumps(figures, ensure_ascii=False))


if __name__ == '__main__':
    main()
