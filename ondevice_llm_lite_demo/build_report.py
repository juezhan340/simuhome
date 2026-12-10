"""中文：读取冻结实验和真实例题，生成以原文架构与实例为主线的复现附件。"""
from pathlib import Path
import json
import statistics
from common import PROJECT, ROOT, DATA, OUT, load, stamp

DOC = PROJECT / 'finally new paper/1129 adahome复现/10_OnDeviceLLMs_Qwen06B微调与纯CPU复现.md'
NAMES = [('svc', 'TF-IDF＋SVC／模板回复'), ('base_f16', '未微调Qwen3-0.6B F16'),
         ('sft_f16', '微调 F16'), ('sft_q8', '微调 Q8_0'), ('sft_q4', '微调 Q4_0')]


def rows(group):
    """中文：只读取对应模型的正式轨迹，不把预检或重跑例题混进主表。"""
    return [json.loads(x) for x in (OUT / 'cpu' / group / 'results.jsonl').read_text('utf-8').splitlines() if x.strip()]


def fraction(metric):
    """中文：同时显示分子分母，避免百分比隐藏题量。"""
    return f'{metric["action_correct"]}/{metric["n"]}（{100*metric["action_correct"]/metric["n"]:.1f}%）'


def main():
    """中文：指标读取冻结JSON，整体框架嵌入独立生图PNG，例题与结果引用SVG。"""
    figs = load(OUT / 'figures.json')
    overview_image = figs.get('overview_generated') or figs['overview']
    generated_link = ''
    if figs.get('overview_generated'):
        generated_link = '[查看原尺寸PNG](assets/' + figs['overview_generated'] + ')'
        if figs.get('overview_generated_prompt'):
            generated_link += ' · [实际完整提示词](assets/' + figs['overview_generated_prompt'] + ')'
        generated_link += ' · [原生SVG总览](assets/' + figs['overview'] + ')。此图仅依据论文文字提示词生成，没有传入参考图片。'
    training = load(OUT / 'training_complete.json')
    manifest = load(DATA / 'manifest.json')
    example = load(OUT / 'example.json')
    case, base = example['case'], example['base']
    audit = load(OUT / 'reply_audit.json')['groups']
    diagnostics = load(OUT / 'diagnostics.json')
    f16_errors = diagnostics['groups']['sft_f16']['error_counts']
    quant_pairs = diagnostics['paired']
    quant_case = {r['id']: r for r in rows('sft_q4')}['T001']
    float_case = {r['id']: r for r in rows('sft_f16')}['T001']
    demo = load(OUT / 'demo' / ('sft_q4_' + case['id']) / 'demo.json')
    summaries = {group: load(OUT / 'cpu' / group / 'summary.json') for group, _ in NAMES}
    score_table = '\n'.join('| '+label+' | '+' | '.join(fraction(summaries[group]['metrics'][family]) for family in ['synthetic', 'noisy', 'paraphrase'])+' |' for group, label in NAMES)
    resource_lines = []
    quality_lines = []
    for group, label in NAMES[1:]:
        s = summaries[group]
        m = s['metrics']['all']
        mem = load(OUT / 'cpu' / group / 'server_evidence.json')
        resource_lines.append(f'| {label} | {s["model_bytes"]/2**20:.1f} MiB | {m["p50_seconds"]:.3f} | {m["p95_seconds"]:.3f} | {m["mean_output_tokens"]:.1f} | {mem["peak_rss_mib"]:.0f} MiB | {mem["load_seconds"]:.2f} |')
        a = audit[group]
        quality_lines.append(f'| {label} | {m["schema_ok"]}/{m["n"]} | {m["reply_nonempty"]}/{m["n"]} | {m["rouge_l_mean"]:.3f} | {a["faithful"]}/{a["n"]} | {a["readable"]}/{a["n"]} |')
    resource_table = '\n'.join(resource_lines)
    quality_table = '\n'.join(quality_lines)
    known = {r['expected']['device'] for r in load(DATA / 'train.json')}
    strata = []
    for group, label in NAMES[1:]:
        r = [x for x in rows(group) if x['family'] == 'synthetic']
        seen = [x for x in r if x['expected']['device'] in known]
        unseen = [x for x in r if x['expected']['device'] not in known]
        strata.append(f'| {label} | {sum(x["grade"]["action_correct"] for x in seen)}/{len(seen)} | {sum(x["grade"]["action_correct"] for x in unseen)}/{len(unseen)} |')
    train_params = training['trainable_parameters']
    cfg = manifest['training']
    output = case['grade']['parsed']
    bvalue = base['grade'].get('parsed', {})
    # 中文：使用相同12题作2／4线程配对速度比较，避免样本构成改变延迟结论。
    timing = []
    for group, label in [('sft_q8', 'Q8_0'), ('sft_q4', 'Q4_0')]:
        timing_path = OUT / 'cpu' / (group + '_threads2_timing') / 'summary.json'
        if timing_path.exists():
            two = load(timing_path)['metrics']['all']
            four_rows = rows(group)[:12]
            four = statistics.median(x['seconds'] for x in four_rows)
            timing.append(f'| {label} | {two["n"]} | {two["p50_seconds"]:.3f} | {four:.3f} |')
    timing_text = '\n'.join(timing)
    text = f'''最后修改：{stamp()}（Asia/Shanghai）

# 10 On-Device LLMs：联合微调与本机纯CPU简版复现

```text
论文挑战 → 对应做法（按正文归纳为两组）
  小模型要同时生成准确控制命令与自然回复 → 领域数据联合监督微调
  CPU与内存有限，需要权衡效果和成本     → 小模型＋16／8／4位部署对照

作者列出3项贡献：①联合任务可行性 ②量化取舍 ③真实用户与域外泛化评测
```

本篇先梳理原文，再围绕真实测试题{case['id']}沿①—⑥走完。代码位于[ondevice_llm_lite_demo](../../ondevice_llm_lite_demo/1_运行入口.md)。本轮是流程与核心思想的简版验证，模型改为本地Qwen3-0.6B；训练用GPU，正式推理全部在本机CPU执行。所有测试回答、失败和耗时均保留，没有重试改正后替换首轮结果。

## 0. 原文整体框架与核心流程

### 0.1 先看整篇论文：本地助手怎样构建、怎样使用、怎样验证

![论文整体框架（依据原文独立生成）](assets/{overview_image})

{generated_link}

整篇论文围绕“资源受限的本地小模型，能否同时做好设备控制命令与自然回复”展开。领域数据、微调和量化用于构建这个助手；在线由一个模型一次生成两类内容；实验再检查任务效果、资源取舍与真实／域外表达的泛化。下面用①—⑥对应本地复现的具体环节。

**①准备领域数据 → ②联合监督微调 → ③生成部署版本，是离线阶段；④纯CPU推理 → ⑤联合输出命令与回复，是用户请求时的一次模型调用；⑥分别评测动作与回复，事后执行。** 三个字符串字段在同一个答案里生成，动作字段供程序消费，assistant字段供用户阅读或语音播报。它没有逐步选工具的Agent循环。

原文使用约3.3万条合成训练、2435条测试，微调Qwen2.5-0.5B／1.5B，并比较16位、8位、4位版本。动作按设备与服务精确匹配；自然语言用BERTScore；另测CPU耗时、真实用户与域外查询。SVC与DistilBERT只做分类，回复依赖模板。原文说明8GB内存、2／4核CPU配置，未给具体CPU或设备型号。[原文出版页](https://aclanthology.org/2025.wnut-1.7/)；[本地中文PDF](../论文/1111_端侧相关的论文/02_OnDeviceLLMs_WNUT-ACL-2025_中文.pdf)。

## 1. 先准备材料并训练：①—③在本机怎样实现

### 1.1 ①准备领域数据：原句、动作标签、回复一起保存

这次直接复用论文引用的[acon96公开合成数据](https://huggingface.co/datasets/acon96/Home-Assistant-Requests)，冻结到提交`75f5abe4a3fc4f30b6ccfeb239f4da30d22b3619`。作者给出的`Run396/P9`仓库本轮访问返回404，因此没有使用其训练代码。原始下载文件保留，不重新编造一份“论文原数据”。

简版取灯、开关、风扇、窗帘、锁、扫地机六类设备的十二种单动作无参数服务，按规范化用户原句全局去重，并剔除同一句对应不同设备／服务的歧义记录。**原数据同一句话经常与多份随机家庭搭配；本轮重新划分，训练与验证、测试之间没有相同的规范化用户原句。** 所以本表不能与论文原划分的准确率直接横比。数据中的cover.open／close统一为HA服务open_cover／close_cover。

原数据的助手回答包含“英文回复＋homeassistant动作代码块”。清洗程序把块内的service、target_device转为service、device，把块前英文放入assistant，组成同一个JSON监督目标。控制答案沿用原数据，不由DeepSeek重新标注；DeepSeek只改写测试说法及辅助审阅。

| 材料 | 本轮数量 | 实际用途 |
|---|---:|---|
| 训练题 | 1536 | 监督学习service、device和assistant三个字段 |
| 验证题 | 96 | 每轮记录答案损失，不参加参数更新；不按它反复调参 |
| 基础测试题 | 128 | 与训练原句隔离，服务类别均衡抽样 |
| 文本扰动测试 | 32 | 从基础题派生大小写、空白、标点扰动 |
| 新说法测试 | 29 | DeepSeek改写32条并另次审阅，去除3条重复说法后保留29条 |

后三类合计189次正式回答，其中变体与基础题相关联，分开报告。它们没有替代原文的真实用户查询和新设备／新服务OOD测试。基础128题中112题的目标实体在训练出现过，16题的实体ID未在训练出现；模型没有家庭注册表可查，因此未知ID错误不能一概解释成“不懂用户意思”。

以主线题{case['id']}看一份材料：用户原句为`{case['command']}`（打开客厅吸顶灯）；独立标签预先写着`{case['expected']['service']}`与`{case['expected']['device']}`，参考回复为“{case['expected']['assistant']}”。标签用于训练题的监督，或测试题的事后评分。正式作答只发送固定system与用户原句，**不发送测试标签、原始家庭system或设备注册表**；图中中文释义仅供读者理解。

### 1.2 ②联合监督微调：命令与回复是同一份训练答案

```text
System：只输出service、device、assistant三字段JSON；回复简短自然，不重复。
User：一条英文家庭指令
   ↓
训练目标：{{"service":"…","device":"…","assistant":"一句英文回复"}}
   ↓
只对这段答案计算损失，更新LoRA；提示位置与补齐位置不计入损失。
```

模型使用D盘既有Qwen3-0.6B原始权重，没有续用MiCU或其他任务的适配器。原生思考关闭；本轮使用LoRA r16、alpha32，覆盖七类线性投影，共{train_params:,}个可训练参数；固定2轮、学习率2e-4、有效批量16，训练阶段计时{training['seconds']:.1f}秒（从训练循环开始到权重保存结束，不含数据准备与首次加载）。GPU为RTX5060 Laptop，PyTorch分配峰值{training['peak_cuda_mib']:.1f}MiB（约{training['peak_cuda_mib']/1024:.2f}GiB）。第一／二轮验证损失为{training['epochs'][0]['validation_loss']:.3f}／{training['epochs'][1]['validation_loss']:.3f}。正式测试不参与训练，也不用于选择检查点。

LoRA是本轮在8GB显存上的简化，原文未使用这套LoRA配置。训练结束将适配器合并为独立权重，再交给CPU后端；部署时不需要GPU，也没有在线调用DeepSeek。

### 1.3 ③生成部署版本：同一个微调检查点做三组比较

未微调基座保留F16对照；同一末轮微调权重导出F16，再量化为GGUF Q8_0和Q4_0。原始权重重复保存了共享嵌入／输出头，导出前先按HF加载逻辑无训练重存基座，让基座与微调F16拥有相同布局，避免把存储差异当成压缩收益。

**原文用bitsandbytes，本轮用llama.cpp GGUF；这两个8／4位实现不等价。** 本轮可以验证量化后能否继续完成联合输出，比较自己的准确率与资源取舍，不能据此复现原文4位下降到81.7%的数值结论。

## 2. 用一条真实请求走完④—⑥：模型输出与评分各自做什么

![真实例题全流程](assets/{figs['example']})

### 2.1 ④纯CPU推理：程序只拼一次提示，模型只回答一次

本机为Intel Core Ultra 5 225H，14核／14逻辑处理器，物理内存约31.5GiB。llama.cpp设置`--device none -ngl 0 -t 4 -tb 4 -np 1`，单请求顺序生成，关闭提示缓存、JSON约束解码与原生思考，贪心生成最多128个token。这里的4是计算线程数，没有绑定四个物理核心，也没有把整机内存硬限制为8GB。

| 提示位置 | {case['id']}实际发送的内容 |
|---|---|
| system | 要求家庭助手输出service、device、assistant三字段；assistant为描述同一动作的一句英文；不重复，不加围栏、解释或emoji |
| user | `{case['command']}` |
| 不在请求里 | 本题标准设备／服务、参考回复、训练损失、评分结果 |

完整system、Qwen聊天模板和HTTP参数保存在[正式逐题轨迹](../../ondevice_llm_lite_demo/outputs/run_v1/cpu/sft_q4/results.中文.md)。每题的request和expected分开存放，评分程序读取expected，模型请求不含它。

### 2.2 ⑤联合输出命令与回复：直接看原始结果

同一道题，未微调F16基座实际输出为：

```json
{base['response']['content'].strip()}
```

本轮微调Q4_0实际输出为：

```json
{case['response']['content'].strip()}
```

微调后的service与device对应本题独立标签，assistant同时给出自然语言确认。**这句回复由模型生成，不是外围程序在动作确定后套模板拼出的。** 基座与微调组使用相同提示、同一题面、同一CPU线程配置。该例专门选来解释微调改善，整体结论看下一章全部题。

### 2.3 ⑥分别评测动作与回复：说对与做对分开看

评分先检查JSON和三个字符串字段，再把生成的service、device与题目预先保存的设备、服务精确比较；不一致即判动作错误。assistant是否非空、ROUGE-L词序重叠以及独立教师语义审阅另列，流畅确认不能代替动作正确。**assistant只是模型生成的文字，不能用作执行成功的证明；状态变化要看后端执行记录。** 后面的评分结果不返回模型，格式错与行为错都不重答。

为演示程序怎样消费这个结果，额外用CPU重跑同一道题，再把真实输出交给最小状态模拟器。它只接受已注册实体、匹配领域和十二种已实现服务；不会拿标准答案替换错误输出。该次额外演示记录中，`{demo['execution'].get('device','')}`从`{next(iter(demo['execution'].get('before', {}).values()), '')}`变为`{next(iter(demo['execution'].get('after', {}).values()), '')}`，动作判分为`{demo['grade']['action_correct']}`。模拟器为便于观察，把初始状态设为动作反向状态。这只展示消费命令的链路；本轮没有连接真实HA或设备。

## 3. 全部结果：微调、量化与CPU开销怎样变化

![测试结果对照](assets/{figs['results']})

### 3.1 控制命令：设备与服务必须同时正确

| 模型或方法 | 基础128题 | 扰动32题 | 新说法29题 |
|---|---|---|---|
{score_table}

这轮微调在基础题与新说法上优于传统分类器，文本扰动集仍落后于SVC，不能用单一分数概括所有输入。Q8与F16总体正确次数相同，但同题配对有{len(quant_pairs['sft_q8']['new_errors_vs_f16'])}次从对变错、{len(quant_pairs['sft_q8']['new_correct_vs_f16'])}次从错变对；Q4新增{len(quant_pairs['sft_q4']['new_errors_vs_f16'])}次错误，另有{len(quant_pairs['sft_q4']['new_correct_vs_f16'])}次纠正，净少29次正确。

SVC在同一训练集上分别预测服务与设备，回复固定为Done，不具备自由回复能力。它保留为传统分类基线，原文另一项DistilBERT对照未复现。未微调基座使用无示例的固定提示，未获得服务清单和设备表；它的成绩只对应这套作答条件，不能泛化为“Qwen0.6B不能控制智能家居”。

| 生成模型 | 训练见过目标实体：112题 | 未见目标实体：16题 |
|---|---|---|
{chr(10).join(strata)}

这张分层表帮助区分语言处理与实体ID恢复。此实验没有给模型设备注册表；生成正确实体ID依赖训练或基座已有知识。它验证单轮领域学习，覆盖范围不包含查状态、长期记忆、条件规则或多Agent协作。

例如基础题T006说“make sure the basement workshop light is on”。微调F16生成light.turn_on，目标却写成light.basement_workshop_zigbee，独立标签是light.basement_workshop_mqtt。模型回复也正确提到“basement workshop light”。原句没有mqtt／zigbee信息，提示又没有设备表：严格评分判实体错误成立，但这条轨迹不能单独证明模型没理解开灯。F16全部189次回答的{189-f16_errors.get('correct',0)}个错误中，{f16_errors.get('wrong_device',0)}次只错实体，{f16_errors.get('wrong_service',0)+f16_errors.get('both_wrong',0)}次服务也不匹配；这里包含关联变体，不能当成同样数量的独立意图。

再用同一道T001看量化引起的变化：

```text
用户：lower the motorcycle garage（关闭摩托车车库门）
独立预期：cover.close_cover → cover.motorcycle
    ├─ F16：{float_case['grade']['parsed']['service']} → {float_case['grade']['parsed']['device']}，正确
    └─ Q4：{quant_case['grade']['parsed']['service']} → {quant_case['grade']['parsed']['device']}，实体错误
```

两版都写出关门动作，Q4把motorcycle写成了motorhome。这里可以直接观察到同源量化后的生成变化，不需要拿另一套题或另一次训练作推断。这是本轮的具体错误实例；总体结论仍按上面的全量配对结果判断。

### 3.2 回复质量：有效JSON、文字非空和语义正确分别统计

| 生成模型 | 结构合法／189 | 回复非空／189 | 回复ROUGE-L | 固定24题语义忠实 | 固定24题英文可读 |
|---|---|---|---:|---|---|
{quality_table}

ROUGE-L只衡量与原始参考回复的词序重叠，合理改写也可能得分低；本轮未计算论文BERTScore。语义审阅固定取前24条基础题，每种服务2条，用DeepSeek盲化组名检查文字是否符合用户动作、是否提错设备及是否可读，不将执行字段的对错混入文字判定。它是辅助教师判断，不能冒充真人评价或确定性评分。

未微调基座的文字回复在辅助审阅中有{audit['base_f16']['faithful']}/24被判忠于请求，但控制命令全部未通过精确匹配。这也解释了为何必须分别看文字与命令，不能因为回复听起来正确就认定设备已被正确控制。

### 3.3 CPU速度与内存：本机实测，加载单独列出

| 生成模型 | GGUF大小 | P50秒 | P95秒 | 平均输出token | 服务进程RSS峰值 | 加载秒 |
|---|---:|---:|---:|---:|---:|---:|
{resource_table}

189条顺序生成，P50／P95为每题本机HTTP请求墙钟分位数；服务启动与预热不计入单题时间。提示缓存关闭，后端每题`cache_n=0`；没有用上一题的前缀命中人为降低延迟。RSS持续采样服务进程及子进程，包含模型加载和推理，未计入外围Python解释器，也不是整机总内存。

另在Q8／Q4上对同一12题加测2线程，与主实验相同12题的4线程成绩配对：

| 部署版本 | 相同题数 | 2线程P50秒 | 4线程P50秒 |
|---|---:|---:|---:|
{timing_text}

本机测量未控制其他桌面任务、CPU频率或功耗，因此只说明这台电脑可以运行及当前配置的资源取舍；不能换算成手机、树莓派或论文设备速度。

## 4. 复现到哪里，证据放在哪里

本轮完成了公开领域数据整理、联合命令与回复微调、同源量化、传统分类和未微调对照、纯CPU全题评测、文本扰动及新说法测试、回复辅助语义检查，以及单题模拟状态执行。训练与测试全程保留原始回答，未改写失败输出。

与原文的主要差别是Qwen3-0.6B替代Qwen2.5、LoRA替代原文常规微调、数据缩小并重新拆分、GGUF替代bitsandbytes、回复使用ROUGE-L与教师审阅。原文真实用户、真正OOD查询、DistilBERT和BERTScore没有复现；本机也没有硬设8GB内存上限。这里的“简版复现成功”只指核心实验链路完成，模型效果好坏按上述结果判断。

| 记录 | 入口 |
|---|---|
| 数据来源、冻结切分与参数 | [数据清单](../../ondevice_llm_lite_demo/data/manifest.中文.md)／[原始数据来源](../../ondevice_llm_lite_demo/data/source.中文.md) |
| 真实训练配置、损失和检查点 | [训练完成证据](../../ondevice_llm_lite_demo/outputs/run_v1/training_complete.中文.md) |
| 四组部署文件及哈希 | [导出清单](../../ondevice_llm_lite_demo/outputs/run_v1/export_manifest.中文.md) |
| 逐题完整提示与原始回答 | [基座](../../ondevice_llm_lite_demo/outputs/run_v1/cpu/base_f16/results.中文.md)／[F16](../../ondevice_llm_lite_demo/outputs/run_v1/cpu/sft_f16/results.中文.md)／[Q8](../../ondevice_llm_lite_demo/outputs/run_v1/cpu/sft_q8/results.中文.md)／[Q4](../../ondevice_llm_lite_demo/outputs/run_v1/cpu/sft_q4/results.中文.md) |
| 固定子集回复审阅 | [辅助语义审阅](../../ondevice_llm_lite_demo/outputs/run_v1/reply_audit.中文.md) |
| 真实CPU重跑及模拟执行 | [主线例题](../../ondevice_llm_lite_demo/outputs/run_v1/demo/sft_q4_{case['id']}/demo.中文.md) |

代码入口、复跑命令与依赖见[运行说明](../../ondevice_llm_lite_demo/1_运行入口.md)。论文整体框架直接显示独立生成的PNG，例题与结果图显示可缩放SVG；原生总览SVG另附链接。
'''
    DOC.write_text(text, encoding='utf-8')
    print(DOC)


if __name__ == '__main__':
    main()
