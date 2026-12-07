# 09：HomeGenii核心——25条参考库、Agent生成与HA原生执行

最后修改：2026-11-28 21:34（Asia/Shanghai）

**当前Demo使用25条独立编写的增强TAP参考规则，检索结果进入真实模型提示词；模型生成自动化配置和Python脚本，再由HA官方automation调用官方python_script执行。** 本轮扩库后已重新生成、部署和验收，64项自动测试通过，25条参考规则各自的模拟行为通过，实际HA的四轮事件与一次时钟触发也通过。

下面把两件事分开讲清楚：第1节说明两份产物如何在HA运行；第2节说明25条库怎么组织、检索结果如何帮助生成。依据为本地[HomeGenii论文](<../finally new paper/论文/1111_规则相关的论文/06_HomeGenii_IMWUT-2026_中文.txt>)§2.1、§5、§6.1、[作者公开仓库](https://github.com/universeMorn/HomeGenii)与[HA官方Python Scripts文档](https://www.home-assistant.io/integrations/python_script/)。作者公开库标明101条；我们的25条是参考其分类与模式独立编写的轻量库。

## 1. HA执行：产物1通过actions调用产物2

![两份实际产物与HA官方执行链路](assets/09_HomeGenii的HA接口与双产物_v4_20261127_2316.svg)

### 1.1 接口由谁提供，文件由谁准备

**产物1是自动化配置。** 官方automation加载它，triggers决定何时唤醒，conditions按需筛选这一轮，actions调用`python_script.homegenii_native_night`。本例conditions为空，空气判断交给脚本执行。

**产物2是Python源码文件。** 放在`D:\homeassistant\config\python_scripts\homegenii_native_night.py`，由官方python_script扫描并注册为同名服务。脚本名和内部逻辑由我们或模型决定；服务发现、沙箱执行以及`hass / data / output / logger`运行环境由HA提供。

本地部署器负责写脚本文件、调用官方`python_script.reload`并保存自动化配置。当前HA没有供本例使用的通用REST上传Python源码入口；写入的是现有HA绑定目录。两份产物保持独立，自动化通过服务名找到脚本。作者自己的安装器没有完整披露，我们实现的是依据论文目标平台与HA官方机制的轻量接法。

### 1.2 本轮实际例子：夜间关电视和主灯、开侧灯，并按PM10控制净化器

需求为：“每天23点关闭客厅电视和主灯，开启侧灯；PM10大于75就开净化器，否则关闭。”为立即验收，另加入一个专用事件触发器，可传阈值调用同一脚本。

产物1的核心字段如下，省略用于记录脚本返回值和完成事件的验收动作。完整[实际自动化配置](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/automation.中文.md)可对照查看。

```yaml
alias: 夜间客厅设备与空气净化控制
triggers:
  - trigger: time
    at: "23:00:00"
  - trigger: event
    event_type: homegenii_native_request
conditions: []
actions:
  - action: python_script.homegenii_native_night
mode: single
```

产物2是本轮真实模型生成并已安装的代码。设备名单、循环和分支都有具体内容；默认threshold为75，验收时可从data传入其他阈值。

```python
# 关闭电视和主灯
for entity_id in ['switch.simuhome_living_room_tv', 'switch.simuhome_living_room_main_light']:
    hass.services.call('switch', 'turn_off', {'entity_id': entity_id}, blocking=True)

# 开启侧灯
hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_side_light'}, blocking=True)

# 读取PM10并处理无效状态
pm10_state = hass.states.get('sensor.simuhome_living_room_pm10')
pm10_value = None
if pm10_state is None:
    logger.warning('PM10传感器不存在，跳过净化器控制')
    purifier_service = 'skipped'
else:
    pm10_raw = pm10_state.state
    if pm10_raw in ['unknown', 'unavailable']:
        logger.warning('PM10状态无效: %s，跳过净化器控制' % pm10_raw)
        pm10_value = pm10_raw
        purifier_service = 'skipped'
    else:
        pm10_value = float(pm10_raw)
        threshold = float(data.get('threshold', 75))
        # 根据PM10与阈值比较控制净化器
        if pm10_value > threshold:
            hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)
            purifier_service = 'turn_on'
        else:
            hass.services.call('switch', 'turn_off', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)
            purifier_service = 'turn_off'

# 输出结果
output['pm10'] = pm10_value
output['threshold'] = float(data.get('threshold', 75))
output['purifier_service'] = purifier_service
```

**下图的目的：确认脚本是否实际执行，以及设备是否达到本轮验收预先设定的状态，属于执行层验证。** 本轮预期由验收程序依据需求独立设定，不能直接把脚本自己的`output`当正确答案。脚本本身是否完整、正确地表达用户需求，还需需求对照和多场景测试；仅凭脚本正常返回、HA与SimuHome两端状态一致，不能证明脚本逻辑正确。

![脚本返回、完成事件与HA和SimuHome双端验收的连贯过程](assets/09_脚本返回与双端验收_v2_20261128_2105.svg)

上图按同一次任务串起执行与验收：脚本调用设备服务后填写`output`，HA将返回字典保存为`native_result`，自动化的下一步把它放进`homegenii_native_completed`事件。我们的验收程序提前订阅该事件，收到本轮`run_id`后先检查返回字段，再分别回读HA状态与SimuHome属性，等待四个开关全部达到预期，异常或超时则失败。

**完成事件确认脚本调用已结束并返回数据；设备命令的处理与状态回报可能仍有延迟，最终成功要靠双端回读确认。** 例如`output['purifier_service']='turn_off'`记录本轮选择调用关闭服务，验收还要看到HA净化器为`off`且SimuHome开关属性为`false`。图中底部验收是我们额外编写的测试逻辑，HA不会自动附加这套双端检查。

例如HA实际PM10为25，不传阈值时，电视和主灯关闭、侧灯开启，净化器关闭；验收传24时，前三项相同，净化器改为开启。传25验证严格“大于”的边界，净化器仍关闭。**本轮没有改传感器读数，改变的是同一脚本的验收参数。**

这段代码不使用旧解释器的devices、memory、home对象，实际由HA官方沙箱运行。[部署脚本副本](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/script.py)与HA目录内文件一致。手写讲解版ha_native_examples/night_energy.py仍保留供对照，本节已经改用真实部署版本。

### 1.3 与原先普通自动化的区别，以及已验证的状态

```text
普通净化器规则：HA触发器 → conditions筛选 → actions直接调用switch.turn_on
增强脚本规则：  HA触发器 → actions调用python_script → 脚本读取状态、循环与分支 → 设备服务
```

两条路径共用官方automation，增强规则多了一个动作程序。触发器仍可表达时间、状态变化或持续时间等条件；脚本中的PM10判断只在本轮被唤醒时运行，后续读数变化不会凭空再次唤醒时间规则。

扩库后实际完成四轮原生事件触发及一轮真实时钟调度，核对脚本output、完成事件、HA状态与SimuHome设备属性。验收后恢复23点配置并关闭演示规则，四设备恢复验收前状态；原有普通净化器规则仍启用。当前服务为`python_script.homegenii_native_night`，自动化配置ID为`homegenii_native_night_v1`。证据见[本轮原生运行汇总](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/summary.中文.md)、[四轮事件](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/native_verification.中文.md)及[真实时钟](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/clock_verification.中文.md)。

## 2. Agent侧：按图中编号看完整生成过程

![按0至7编号的Agent流程与两路输入](assets/09_HomeGenii的Agent核心组件_v3_20261128_1750.svg)

### 2.1 完整例子：逐项对应图中的0—7

沿用第1.2节的真实夜间任务，以下输入和结果取自2026-11-27扩库后的运行记录。编号用于定位模块：2→3准备参考代码，4准备家庭快照，两路在5汇合；不要求实际代码严格按编号串行读取。

#### 0 准备库与索引：先让规则能够被检索

**输入是25条参考规则。** 每条有需求描述、目标类别、控制模式、触发方式和Python代码；它们覆盖四类家居目标、五种控制模式，各模式5条。完整目录移至本文最后的第2.4节。

检索器用描述与代码计算TF-IDF词汇特征，用AST计数表达分支、循环、计算等行为，再融合相似度、形成四个簇，并以簇标签训练轻量查询分类器。**这一模块交给2的是规则索引、簇分组和查询分类器**；四个算法簇不等同于四类目标，也不等同于五种控制模式。

#### 1 用户原始需求：明确这次要生成什么

用户要求：“每天23点关闭客厅电视和主灯，开启侧灯；读取客厅PM10，大于75就开净化器，否则关闭。”为立即验收，本次还允许专用事件传入其他阈值，日常默认仍是75。

**原需求同时交给2和5。** 2据此查参考，5生成时仍保留这段原文；取回参考后，不用参考里的旧阈值或旧动作替代本次要求。

#### 2 规则检索器：从25条中实际选出两条

**输入是1的需求和0的索引。** 查询分类器先选出簇`1、0、3`，再在这些簇中按余弦相似度排序，实际输出`air`和`poll`两条参考，交给3压缩。

| 实际返回项 | 原规则包含什么 | 给本次生成提供的参考 |
|---|---|---|
| air，相似度0.12665 | 原触发器为PM10大于75；脚本检查净化器是否关闭，再调用开关服务 | 怎样读取设备状态并调用净化器服务 |
| poll，相似度0.07702 | 原触发器每60秒启动；脚本读PM10，大于150时发演示通知 | 怎样把传感器字符串转为数值并比较阈值 |

这次没有取回night规则。两条参考都偏向空气控制，电视与灯的组合仍要由5结合原需求和平台约束生成。

#### 3 压缩增强器：把参考变成较短的模型输入

**输入是2返回的两条完整记录，输出是两条description＋script参考。主要缩减来自删除记录字段，脚本本身只做去注释和格式规范。** 最后再把JSON中的排版换行与多余空格去掉，作为较短的模型输入。

以实际取回的`poll`为例，下面展示**整条参考记录**的前后变化。两段JSON均展开排版便于核对；`script`字符串中的`\n`表示脚本换行，实际发给模型时还会使用一行紧凑JSON封装。

**处理前：完整检索记录。** 除描述和脚本，还包含规则ID、目标类别、控制模式、名称、触发器、意图、计划、所属簇和检索得分。

```json
{
  "id": "poll",
  "taxonomy": "health",
  "pattern": "poll_timeout",
  "description": "轮询 每分钟 状态 空气质量 PM10 通知 polling interval",
  "rule": {
    "name": "每分钟检查空气质量",
    "trigger": {
      "kind": "interval",
      "seconds": 60
    },
    "script": "# 中文：独立编写的参考规则：每分钟检查空气质量\nif float(hass.states.get(\"sensor.simuhome_living_room_pm10\").state) > 150:\n    hass.services.call(\"notify\", \"demo\", {\"message\": \"请检查空气质量\"})",
    "intent": "每分钟检查PM10并在严重超标时提醒",
    "plan": [
      "每60秒唤醒",
      "检查PM10大于150",
      "发送演示通知"
    ]
  },
  "cluster": 1,
  "score": 0.07702
}
```

**处理后：只保留供生成模型参考的description和script。** `rule`外壳和其他字段被裁掉，脚本删除首行注释并通过AST重新输出，阈值150、读取PM10和发送通知的逻辑保持原样。

```json
{
  "description": "轮询 每分钟 状态 空气质量 PM10 通知 polling interval",
  "script": "if float(hass.states.get('sensor.simuhome_living_room_pm10').state) > 150:\n    hass.services.call('notify', 'demo', {'message': '请检查空气质量'})"
}
```

可直接看到，原来占了多行的ID、分类、触发器和计划等内容不再进入模型参考。单看`poll`的Python脚本，只从164字符变为139字符；单双引号变化属于格式规范，没有简化控制逻辑。两条实际参考`air + poll`的整体缩减拆开如下：

| 处理阶段 | 两条参考合计字符数 | 本阶段做了什么 |
|---|---:|---|
| 完整检索记录，格式化JSON | 1367 | 保留全部字段及检索元数据 |
| 只保留description和script，格式化JSON | 577 | 删除其余字段，并去掉rule外壳 |
| 脚本经AST重新输出，仍用格式化JSON | 501 | 去脚本注释、规范引号等格式，JSON转义长度也随之变化 |
| 一行紧凑JSON，实际发送形式 | 464 | 去JSON排版换行、缩进和分隔符旁的空格 |

因此，这里的“压缩增强器”实际采用的是**字段裁剪＋代码和JSON格式精简**。完整参考里的原触发器已被裁掉，`description`仍保留“每分钟”等文字线索；生成模型需要结合本次需求重新生成触发器。AST等价检查只证明保留的脚本逻辑相同，不能说整条规则的全部信息无损保留，也不能把字符比例当成token收益。

#### 4 家庭上下文：告诉模型当前能操作谁

**输入是当前HA的状态列表及本例固定的五个实体ID。** 从列表中按ID提取名称和状态，得到如下运行时快照，交给5；这里没有额外调用LLM去发现全屋设备。

| 用途 | 交给模型的实体ID | 当时状态 |
|---|---|---|
| 客厅电视 | switch.simuhome_living_room_tv | on |
| 客厅主灯 | switch.simuhome_living_room_main_light | on |
| 客厅侧灯 | switch.simuhome_living_room_side_light | on |
| 客厅净化器 | switch.simuhome_living_room_purifier | on |
| 客厅PM10 | sensor.simuhome_living_room_pm10 | 25 |

参考规则帮助表达程序逻辑，这份快照让模型使用当前家庭的具体ID。27实体的独立模拟家庭和这份五实体HA快照是不同数据源，本次原生生成使用后者。

#### 5 生成模型：合并原需求、压缩参考和家庭快照

**输入包含四部分：1的原需求、3的两条短参考、4的五实体快照，以及系统指令中的HA输出格式、可用API和本例控制流程要求。** 它们组成真实模型请求，输出intent、plan和两份可交付产物。

```text
1 原始需求 ─────────────────┐
2 检索 → 3 压缩参考 ────────┼→ 5 真实模型 → 意图/计划＋自动化配置＋Python脚本
4 当前HA五实体快照 ─────────┤
HA原生格式与API约束 ────────┘
```

| 输出 | 本次实际生成内容 |
|---|---|
| intent和plan | 概括用户意图，并说明关电视/主灯、开侧灯、读取PM10、分支控制净化器的计划，供7审阅 |
| 产物1：自动化配置 | 每天23:00或专用事件触发；conditions为空；actions调用python_script.homegenii_native_night |
| 产物2：Python脚本 | 循环关电视和主灯，开侧灯，读PM10并检查无效状态；严格大于阈值则开净化器，否则关，默认阈值75 |

例如生成代码中的空气控制核心为：

```python
# 中文：生成代码的核心片段；pm10_value已从真实HA读数转换。
threshold = float(data.get('threshold', 75))
if pm10_value > threshold:
    hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)
else:
    hass.services.call('switch', 'turn_off', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)
```

poll参考里的“150时发通知”被改成了本次要求的“默认75时控制净化器”，说明最终产物需要重新生成，不能直接安装取回的旧规则。电视和灯的组合还依赖原需求、系统流程约束及模型自身能力，不能全部归功于检索。完整自动化和脚本见第1.2节及[本次候选](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/candidate.中文.md)。

#### 6 规则检查器：结构、API限制与编译检查

**输入是5生成的自动化配置与脚本。** 这一块拆成两个程序检查：6a由`validate_native()`检查字段类型、固定触发器与动作、实体是否属于真实上下文、服务白名单及允许的Python语法；6b由`official_compile()`在实际HA容器内调用该版本使用的RestrictedPython编译器。`intent`和`plan`在6a只检查数据类型，没有自动判断其中的内容是否完整满足用户原句。

**本次第一轮即通过，结果交给7，没有发生额外纠错调用。** 若6a或6b失败，错误连同上一版候选返回5，最多生成三轮。静态检查和编译通过，说明候选符合这些平台与本例限制；它们尚未执行设备，也没有证明需求语义正确。完整输入、参考和检查结果见[真实生成记录](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/generation.中文.md)。

#### 7 审阅、部署与回读：把通过检查的两份产物交给HA

**6与7合起来可分为下图六个子步骤：6a、6b、7a、7b、7c、7d。** 这里分别回答“格式和API是否允许”“候选是否符合原句”“能否部署”“设备实际行为是否达标”。前面第1.2节的“脚本返回与双端验收”图，只展开本图虚线框内的7c和7d，未覆盖前面的静态检查与需求审阅。

![步骤6与7的静态检查、需求核对、批准部署及执行验收](assets/09_步骤6与7的检查审阅及执行验收_v1_20261128_2131.svg)

**7a的实现边界需要明确：当前代码只有批准开关，没有独立的“用户原句与候选是否等价”的语义判定器。** 候选、`intent`、`plan`和源码可供操作者对照审阅；入口用`--approve`放行，`approval.json`记录批准标记、时间、范围和脚本哈希。现有记录没有逐项语义审阅结论，因此不能把`approved=true`写成“自动语义检查已经通过”。本例系统提示词还明确指定设备、触发器、默认阈值和控制流程，候选生成本身受到较强约束。

**7b负责实际部署，7c负责触发运行，7d负责按预先设定的需求目标检查实际结果。** 源码写入HA的`python_scripts`目录，经官方reload发现服务，再保存并回读自动化配置。随后进行专用事件与真实时钟触发，检查脚本返回值，并独立查询HA实体状态和SimuHome开关属性，结束时记录结果并恢复设备和配置。7c或7d失败会报错并记录，没有自动把行为失败交回模型修复的循环。

本轮7d中的预期写在`verify_native()`和`verify_native_clock()`里：电视关、主灯关、侧灯开，净化器根据实际PM10与本轮阈值的严格大于关系决定开关。它们由我们依据本例需求编写，独立于候选脚本的`output`，因此也能发现部分“脚本正常运行但逻辑不符合需求”的错误。例如把净化器判断方向写反，会在下列开、关对照中失败；若只检查HA与SimuHome是否相等，两端共同执行错误动作就会漏过。

| 已执行场景 | 真实PM10 | 使用阈值 | 按需求预先设定的净化器目标 | 检查内容 |
|---|---:|---:|---|---|
| 事件触发，不传threshold | 25 | 默认75 | 关闭 | 默认参数与关闭分支 |
| 事件触发，传入threshold=24 | 25 | 24 | 开启 | 严格大于时的开启分支 |
| 事件触发，传入threshold=25 | 25 | 25 | 关闭 | 相等边界不能开启 |
| 事件触发，传入threshold=26 | 25 | 26 | 关闭 | 小于阈值时的关闭分支 |
| 真实时钟触发，临时设置近期时刻 | 25 | 默认75 | 关闭 | 官方time触发器实际唤醒同一自动化 |

五个场景同时核对其余三个开关的目标。事件验收还逐轮检查输出中的PM10、阈值与动作，测试时先把四个开关设为预期的反面，避免设备原本就处于目标状态造成假阳性。时钟验收临时把时间设为约12秒后，测试结束再恢复23:00配置。

**因此，原生验收既检查执行链路，也检查了这一任务在上述有限场景中的需求行为；完整脚本正确性仍没有被证明。** 当前没有把任意用户原句自动变成验收标准的通用模块，也未在本轮覆盖所有异常、额外副作用或其他传感器情境。

本次PM10为25、默认阈值75时，结果是**电视关、主灯关、侧灯开、净化器关**，HA与SimuHome回读一致。另用阈值24验证开启、阈值25验证相等边界，并实际等待HA时钟触发一次。验收后恢复设备，保留产物并关闭演示自动化。证据见[批准记录](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/approval.中文.md)、[部署记录](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/deployment.中文.md)、[事件验收](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/native_verification.中文.md)及[时钟验收](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/clock_verification.中文.md)。

### 2.2 论文方法与当前轻量实现的边界

图中0—3保留了论文的规则库、融合聚类、查询分类、检索与压缩流程，具体使用TF-IDF、AST计数、KMeans和LogisticRegression，未重训原BERT/GNN/DMM。当前规则还绑定具体模拟实体，未实现原文全部参数化模板抽象和压缩变换。

图中4在论文里通过LLM提取目标与实体，再检索家庭上下文；当前原生Demo采用固定五实体的真实HA快照。5—7完成真实模型生成、检查反馈、批准和原生部署，但实际HA验收目前只覆盖上述夜间综合任务。25条参考规则各自通过的是独立模拟行为验收。

### 2.3 其他查询的实际检索结果

| 实际查询 | 返回的两条参考 | 说明 |
|---|---|---|
| 第1节的夜间设备与空气联合需求 | air、poll | 与8条库时相同，仍偏向空气相关参考；本轮生成结果通过原生验收 |
| 漏水时关闭所有开启的指定水阀，再提醒 | leak_protection、smoke_shutdown | 两条都提供按分组筛选、批量关闭、随后通知的写法 |
| 每分钟汇总电视和咖啡机功率，超1000瓦只关咖啡机 | power_budget、coffee_after_return | 第一条直接提供求和及优先级动作，第二条仅有设备相关性，不能照搬它的触发逻辑 |
| 进入睡眠模式，关电视和咖啡机、开夜灯 | sleep_mode、coffee_after_return | 第一条是模式转换与设备组合的主要参考 |

例如漏水查询，模型会看到一条“遍历water_valve标签，只关闭当前开启阀门”的代码，以及一条“批量关闭后通知”的代码。再结合目标家庭中实际存在的阀门ID，才生成可部署程序。这个例子只展示本地库的检索结果，未给真实家庭安装漏水规则。

全部25条库内同义查询中，22次前两名包含对应参考规则。air_reminder、door_night_light、presence_vote三条未取回自身，说明小检索器对冷却、夜间约束和投票语义仍有不足。**这是库内检索检查，不是独立泛化评测或LLM生成准确率。** 详细得分、簇概率与返回项见[覆盖和检索记录](../homegenii_lite_demo/outputs/rule_library_25_20261127/retrieval_audit.中文.md)。

### 2.4 规则库的分类依据与25条完整目录

论文§5.1按安全、资源效率、健康福祉、个性化四类目标分解触发与行为，再映射到五种控制模式，并把具体实例抽象成参数化模板。论文提到每种模式合成5—8个实例。我们采用**五种模式各5条，共25条**；目标分布为安全6、效率7、健康6、个性化6。模式标签描述控制结构，目标标签描述用途，聚类器学到的四个簇另外计算，三者不要混同。

库中每条包含稳定ID、目标类别、主要模式、描述、触发配置、Python参考代码、意图与执行计划。以下名称对应实际代码，完整源码与触发器见[25条规则逐条展开](../homegenii_lite_demo/outputs/rule_library_25_20261127/library.中文.md)。

参考规则绑定的是27个明确标记为模拟的实体，用来表达多样逻辑；新增烟雾、漏水、水阀、湿度和功率实体没有安装到真实HA。天气、通知仍是本地fixture。真实HA原生验收目前覆盖第1节这一个完整夜间任务，不能把25条参考库说成25条都已真实部署。

| 序号 | 规则ID与名称 | 目标 | 主要模式 | 关键逻辑 |
|---|---|---|---|---|
| 01 | `air`：空气质量超标开启净化器 | 健康 | 条件与循环 | 空气超标时启动关闭中的净化器 |
| 02 | `night`：夜间节能并保留必要设备 | 效率 | 条件与循环 | 23点关闭非必要设备，保留夜灯和安防 |
| 03 | `average`：按平均温度控制风扇 | 健康 | 聚合与计算 | 晚上按卧室和书房平均温度调风扇 |
| 04 | `sequence`：开门后短时间运动提醒 | 安全 | 复杂事件序列 | 开门后120秒内检测到运动就提醒 |
| 05 | `duration`：门持续打开提醒 | 安全 | 轮询与超时 | 门持续打开120秒提醒 |
| 06 | `weather`：根据天气调整浇水 | 效率 | 条件与循环 | 早上6点根据天气关闭或开启浇水 |
| 07 | `away`：切换离家模式 | 效率 | 状态机 | 进入离家模式时关闭非必要设备 |
| 08 | `poll`：每分钟检查空气质量 | 健康 | 轮询与超时 | 每分钟检查PM10并在严重超标时提醒 |
| 09 | `return_home`：回家模式开启欢迎灯 | 个性化 | 状态机 | 仅从离家切回居家时开启欢迎设备 |
| 10 | `sleep_mode`：进入睡眠模式 | 个性化 | 状态机 | 进入睡眠模式关闭非必要设备并保留夜灯 |
| 11 | `vacation_mode`：度假模式的设备策略 | 效率 | 状态机 | 度假时关电暖器，并按天气决定花园浇水 |
| 12 | `guest_mode`：访客模式与隐私 | 个性化 | 状态机 | 访客模式开启玄关照明，并按用户选择关闭室内摄像头 |
| 13 | `vacancy_delay`：无人五分钟关闭设备 | 效率 | 轮询与超时 | 连续无运动五分钟再关电视与夜灯，有运动则取消计时 |
| 14 | `humidity_duration`：持续高湿再除湿 | 健康 | 轮询与超时 | 湿度持续大于65达到两分钟才开除湿机 |
| 15 | `air_reminder`：空气提醒带冷却 | 健康 | 轮询与超时 | 每分钟检查空气，偏高时提醒，但十分钟内不重复 |
| 16 | `double_motion`：短时间两次运动开灯 | 个性化 | 复杂事件序列 | 20秒内连续两次运动上升沿触发玄关灯，配对后清空 |
| 17 | `door_night_light`：夜间开门后运动开灯 | 个性化 | 复杂事件序列 | 22点到次日6点，开门后90秒内运动才开玄关灯 |
| 18 | `departure_sequence`：运动后关门提醒检查 | 安全 | 复杂事件序列 | 运动结束后60秒内关门时提醒检查，不把这个线索当作确定离家 |
| 19 | `coffee_after_return`：回家后运动再开咖啡机 | 个性化 | 复杂事件序列 | 到家传感器先报告到家，三分钟内再运动且仍为居家模式才开咖啡机，每次只用一次 |
| 20 | `max_temperature`：按最高室温开风扇 | 健康 | 聚合与计算 | 14点取两室最高温，大于30开风扇，否则关 |
| 21 | `temperature_difference`：按内外温差辅助通风 | 效率 | 聚合与计算 | 18点室内平均温比室外高至少3度且室外不低于18度才开风扇 |
| 22 | `presence_vote`：多传感器多数提醒 | 安全 | 聚合与计算 | 每30秒统计三路运动，至少两路从不满足变为满足时提醒一次 |
| 23 | `power_budget`：总功率超限关闭低优先设备 | 效率 | 聚合与计算 | 每分钟汇总电视与咖啡机功率，超过1000时仅关低优先级咖啡机 |
| 24 | `smoke_shutdown`：烟雾事件关闭指定组并通知 | 安全 | 条件与循环 | 模拟烟雾事件关闭用户指定组并提醒，保留照明和安防 |
| 25 | `leak_protection`：漏水关闭水阀组 | 安全 | 条件与循环 | 漏水时仅关闭指定水阀组中开启的阀门，然后提醒 |

## 3. trigger可选项：HA官方类型、配置示例与当前Demo范围

### 3.1 类型与参数由谁规定

`triggers`是自动化配置中的触发器列表；列表里每个`trigger`字段指定该条触发器的类型。例如`trigger: time`由HA按时间触发器解释，配套读取`at`；`trigger: event`由HA按事件触发器解释，配套读取`event_type`。类型名称、必填字段和运行行为由HA官方组件及相应集成定义，模型负责按照这些约定填写配置。[官方触发器说明](https://www.home-assistant.io/docs/automation/trigger/)

```text
HA核心与已加载集成：提供触发器类型、字段约束和监听实现
    ↓
我们的生成器：给模型说明允许的类型、当前实体与本次需求
    ↓
模型生成：triggers配置 + conditions配置 + actions配置
    ↓
部署检查与HA配置校验：确认类型、字段和依赖可用
    ↓
HA监听时间、实体变化或事件；触发后检查conditions，再执行actions
```

下面采用与本文原生Demo一致的YAML写法。它是一份常用类型与传统集成入口的说明，不是所有HA版本的封闭枚举。2026-11-28在线官方文档还列出`light.turned_on`等更具体的类型；本机此前验收使用HA 2026.6.4，不能把新版文档中的全部入口视为本机已验证能力。[官方完整触发器目录](https://www.home-assistant.io/triggers/)

### 3.2 常见可选类型与所需字段

| `trigger`值 | 触发含义 | 主要配套字段 | 家庭任务例子 |
|---|---|---|---|
| `time` | 到达指定时刻 | `at` | 每天23点执行夜间场景 |
| `time_pattern` | 时、分、秒匹配周期模式 | `hours`、`minutes`、`seconds` | 每分钟检查一次空气质量 |
| `state` | 实体状态或指定属性发生匹配变化 | `entity_id`、`from`、`to`、`attribute`、`for` | 门从关到开，或打开后持续45秒 |
| `numeric_state` | 数值跨过阈值或进入指定区间 | `entity_id`、`above`、`below`、`attribute`、`for` | PM10从不超过75变为超过75 |
| `event` | HA事件总线收到匹配事件 | `event_type`、可选`event_data` | 收到`homegenii_native_request`演示请求 |
| `template` | 模板结果由假变真 | `value_template`、可选`for` | 两个房间同时满足通风条件 |
| `sun` | 到达日出或日落时刻，可设置偏移 | `event`、可选`offset` | 日落前15分钟开启室外灯 |
| `homeassistant` | HA启动或关闭 | `event: start`或`shutdown` | HA启动后执行一次初始化检查 |
| `mqtt` | 收到匹配Topic和内容的MQTT消息 | `topic`、可选`payload`、`value_template` | 收到指定按钮的MQTT消息 |
| `webhook` | 收到指定Webhook请求 | `webhook_id`及访问、方法配置 | 外部系统发送到家通知 |
| `zone` | 人员或设备追踪实体进入、离开区域 | `entity_id`、`zone`、`event` | 某成员进入家的地理围栏 |
| `geo_location` | 指定来源的地理事件进入、离开区域 | `source`、`zone`、`event` | 地理告警事件进入关注区域 |
| `tag` | 扫描指定标签 | `tag_id`、可选`device_id` | 扫描床头NFC标签进入睡眠场景 |
| `conversation` | Assist匹配自定义语句 | `command` | 用户说出约定的场景口令 |
| `calendar` | 日历事件开始或结束 | `entity_id`、`event`、可选`offset` | 会议开始前关闭电视 |
| `device` | 集成提供的设备专用触发 | `device_id`、`domain`、`type`等，随集成变化 | 遥控器双击或设备专用告警 |
| `persistent_notification` | HA持久通知新增、更新或移除 | 可选`notification_id`、`update_type` | 指定系统通知出现时执行后续处理 |

表中的字段用于定位配置，必填与可选关系需继续查看该类型的官方说明。`mqtt`依赖MQTT集成，`calendar`需要日历实体，`device`的类型由对应集成提供；不能只把`trigger`字符串换掉而保留其他类型的参数。本地源码入口可对照`ha_core_official/core/homeassistant/components/homeassistant/triggers/`及各集成的`trigger.py`，这些参考源码不等同于当前运行容器的逐文件版本。

### 3.3 三种容易混淆的需求怎样填写

以下均为**独立的触发器配置片段**，分别表达不同需求；需要与对应的conditions和actions组合后才是完整自动化。其中门传感器ID仅为示例，没有据此创建或部署设备。

**需求A：PM10跨过75时执行一次。** 使用`numeric_state`，`above: 75`表示严格大于75：正常数值序列`70 → 80 → 90`只在进入大于75区间时触发一次；回到70后再升到80，才产生下一次跨越。若要持续超标期间每分钟检查，使用需求B的周期触发方式。[数值阈值触发说明](https://www.home-assistant.io/triggers/numeric_state/)

```yaml
# 中文：监听PM10进入严格大于75的区间。
triggers:
  - trigger: numeric_state
    entity_id: sensor.simuhome_living_room_pm10
    above: 75
```

**需求B：每分钟读取一次PM10，再决定开关净化器。** 使用`time_pattern`；下面的`seconds: "0"`在每分钟第0秒匹配。触发后由脚本读取PM10并做分支判断，与参考库`poll`表达的周期检查思路对应。参考库模拟配置使用的`{"kind": "interval", "seconds": 60}`是本地引擎格式，部署到HA时需要转换为官方格式；按整分钟匹配与从规则启用时刻起每隔60秒的相位也可能不同。[时间模式触发说明](https://www.home-assistant.io/triggers/time_pattern/)

```yaml
# 中文：每个整分钟唤醒一次；PM10判断放在conditions或脚本中。
triggers:
  - trigger: time_pattern
    seconds: "0"
```

**需求C：门打开并连续保持45秒后提醒。** 使用`state`加`for`，示例假定门传感器以`on`表示打开。持续期间关门会取消本次等待，再次开门重新计时；保持打开超过45秒后触发一次，不会自动每45秒重复通知。HA重启或自动化重新加载会重置`for`等待，若需求涉及跨重启计时，需要另外保存截止时间。[状态变化与持续时间说明](https://www.home-assistant.io/triggers/state/)

```yaml
# 中文：示例门传感器打开后，连续保持45秒再触发。
triggers:
  - trigger: state
    entity_id: binary_sensor.example_door
    to: "on"
    for: "00:00:45"
```

一个自动化可以有多条触发器，任意一条满足就能启动。本文`time + event`表示“23点到达，或者收到专用事件”；需要“PM10超阈值并且有人在家”时，可用数值跨越触发，再通过conditions检查当前是否有人。若需求还包括“PM10已经超标时有人刚回家也要执行”，还需监听人员到家，再检查两个当前条件，避免遗漏另一个变化入口。[多触发器与条件组合说明](https://www.home-assistant.io/docs/automation/trigger/#using-several-triggers)

### 3.4 当前夜间Demo对模型开放到什么程度

当前`homegenii_lite_demo/native_ha.py`的`SYSTEM`明确要求两条固定配置，`validate_native()`也检查必须一致：

```yaml
# 中文：当前Demo固定的两种启动方式，任意一种都调用同一脚本。
triggers:
  - trigger: time
    at: "23:00:00"
  - trigger: event
    event_type: homegenii_native_request
```

`time`承担日常23点运行，`event`用于立即验收以及传入不同阈值。这两个类型都是HA原生提供的，本Demo额外限定了类型、时刻和事件名。因此，本次原生验收能证明这套固定配置与脚本能够运行；模型自主选择其他触发器、生成任意组合规则的能力尚未由这个例子验证。

本节新增示例已依据官方文档核对语义，未部署到HA，也没有扩大此前原生验收的范围。脚本里的PM10判断只在自动化被唤醒后执行；每天23点触发的规则，不会因为之后PM10变化而自动再次运行。
