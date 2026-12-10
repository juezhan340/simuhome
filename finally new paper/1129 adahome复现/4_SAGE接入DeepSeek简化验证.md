最后修改：2026-12-08 00:33（Asia/Shanghai）

# 4 SAGE核心架构与DeepSeek简版复现

```text
SAGE：挑战 → 对应方案（按原文内容归纳）
  不知道用户偏好     → 检索交互历史＋用户画像
  设备接口繁多易用错 → 按需查API文档，再调用设备接口
  自然描述难定位设备 → 用设备照片与CLIP匹配用户描述
  未来条件需持续监测 → 生成判断代码＋后台检查，命中后唤起Agent
  复杂任务需多步协作 → 主Agent动态选工具，根据实际结果继续处理

作者原文列出6项贡献：
  ①个性化工具    ②设备交互工具    ③照片消歧工具
  ④条件代码监控  ⑤SAGE系统整合    ⑥50题评测集
```

这次属于**基于官方源码的简版复现**。第0章先梳理官方架构；从第1章起，沿用[MiCU文档](3_MiCU复现文档.md)的讲法，围绕同一道真实例题，按准备材料、接好组件、实际执行、独立评分的顺序说明我们怎样实现它。

主线例题是`frige_door_light`：“**当我打开冰箱时，打开餐厅的灯**”。这题在正式轮实际经过①—⑥，并调用③a CLIP，适合把整套架构串起来。图文编号始终沿用第0章；后面的原始调用编号只用于查证据。全部14题结果和失败分析保留在第5章。

## 0. 先看官方源码：SAGE的核心架构是什么

SAGE把用户请求交给一个能选择工具的主Agent。工具既可以是普通程序，也可以在内部再调用LLM；每次工具结果返回后，主Agent继续决定下一步，或者结束回答。**核心是“模型选择动作、工具执行动作、观察再交回模型”的循环。** 这一组织关系来自[官方源码](https://github.com/SAIC-MONTREAL/SAGE)，图中尚未加入本轮DeepSeek、SQLite等替换。

![SAGE官方源码核心架构](assets/4_SAGE源码核心架构_v1_20261204_162524_preview.png)

[打开可缩放的SVG原图](assets/4_SAGE源码核心架构_v1_20261204_162524.svg)。图中①—⑥始终指同一组模块，③a表示③设备子Agent内部的CLIP工具；独立评分放在第4章，不属于这套Agent的运行模块。

先区分三种核心Agent工具与三个非Agent工具。这里的“工具”是可调用的程序入口，内部既可以封装ReAct循环，也可以只执行固定步骤；调用LLM本身不等于拥有Agent循环。编号沿用上图。

```text
三个核心Agent工具：模型反复选择下一步，执行结果回到各自的循环
  ① SAGE主Agent    请求 → LLM选顶层工具 → 框架调用 → 观察交回LLM ↺ → 最终回答
  ③ 设备子Agent   任务 → LLM选规划／文档／消歧／读状态／执行命令 → 观察交回LLM ↺ → 结果返回①
  ④ 条件子Agent   任务 → LLM选规划／文档／消歧／Python试跑 → 观察交回LLM ↺ → 函数名与结果返回①

三个非Agent工具：内部为固定流程；前两个调用LLM，第三个直接执行接口程序
  ② 用户偏好工具 user_preference_tool
      收到query＋user_name → 检查参数和用户 → 检索该用户的相关历史
      → 拼入历史、用户档案和问题 → 调一次LLM解释偏好 → 返回给调用它的①
      源码：UserProfileTool._run → llm_chain.predict(**inputs)；没有自主选工具的循环。

  ③④共用的设备交互规划器 api_usage_planner
      收到任务 → 程序拼入设备列表、能力说明和规划要求 → 调一次LLM生成计划 → 返回给③或④
      源码：SmartThingsPlannerTool._run → self.chain.run(command)；返回计划后即结束。
      计划建议“先找灯、再开灯”；具体调用与执行仍由③决定，规划器不自行执行这些步骤。

  ③内部的设备命令工具 execute_command
      收到设备ID、组件、能力、命令和参数 → 解析并检查设备ID → 组装SmartThings请求
      → 调设备API（本轮接模拟后端）→ 返回接口结果或错误 → 由③决定下一步
```

上面是六个例子。论文表Ⅰ共列23项工具，其中4项标为Agent工具；第四个是邮件与日历Agent，本轮未启用。用户偏好工具和设备交互规划器可称为固定工作流，论文仍将它们标为非Agent工具。普通工具的接口和执行程序预先写好，④交给Python执行工具试跑的条件函数则由模型现场生成。

### “半自动化规则”：条件检查程序化，后续动作仍交给Agent

这里沿用讨论中的“半自动化规则”作为理解提示，特指下面B例子的结构：**生成的代码负责检查冰箱门；条件命中后唤起①主Agent，再由①安排③开灯。** 登记的是“条件代码＋动作文字”，开灯动作仍需Agent处理；整个过程无需人工介入。“半自动化”是本文的解释性称呼，论文称之为持久命令处理。

**这里的request指“一次交给①主Agent处理的顶层请求”，不是一次设备API调用，也不是每一次LLM调用。** 同一道“冰箱打开后开灯”任务，会先后产生两次request：

```text
request_001：用户发出“冰箱打开后开餐厅灯”
             → 外围程序调用①主Agent → 设置条件自动化

request_002：⑥后台监控读取设备状态，检测到冰箱门从closed变open
             → 发出通知 → 外围程序再次调用①主Agent → 处理“打开餐厅灯”
```

第一次由用户指令发起；第二次由后台条件通知发起，用户没有再说一遍。每次request内部都可能包含多次LLM调用和工具调用。下面A即时开灯题只有一次request；B条件自动化题有上述两次。

**先区分两种请求：立即执行设备动作，还是先建立条件自动化。** “打开床边灯”要求现在开灯；“冰箱打开后开餐厅灯”要求先设置规则，等未来开门时再执行。SAGE按请求选择工具，每道题需要的Agent组合可以不同。

```text
A “打开床边灯”——现在执行
  ①主Agent → ③设备Agent：定位床边灯、查接口、调用开灯命令
           → 灯变为on → 返回完成结果
  本轮实际：④条件Agent调用0次；⑤条件注册工具调用0次。
  这条请求不需要建立等待开门之类的触发规则。

B “冰箱打开后开餐厅灯”——先设置条件自动化，等事件发生
  第一次请求 request_001：
    ①主Agent → ②查偏好 → ③确认冰箱和餐厅灯
             → ④生成并试跑“冰箱main门是否打开”的判断函数
             → ①调用⑤，把函数和后续“开餐厅灯”任务登记到⑥
    此时门closed、灯off；主Agent可以回复“已设置”。

  等待期间：
    ⑥普通后台每10秒运行已登记函数，持续读取门状态
    门仍closed → False，继续等待；门变open → False变True，发出通知

  第二次请求 request_002：
    外围程序收到通知 → 再次调用① → ①选择③ → ③调用开灯命令
                    → 灯变为on → 返回完成结果
  本轮实际：④条件Agent调用1次；⑤条件注册工具调用1次。
```

上面对应正式复现中的`turn_on_bedside_light`和`frige_door_light`，两题都通过原断言。**条件Agent在B中负责生成触发条件判断代码，A中没有调用它。** 工具选择由主Agent的ReAct循环决定，源码没有要求每条请求顺次经过所有Agent；上图是这两题实际发生的调用路径。

B中④实际生成并登记的函数节选如下，来自正式`result.json`的`registered_code`。省略认证设置和测试接口绑定，保留真实设备ID、读取和判断语句，并补一行中文注释。

```python
def is_main_fridge_door_open():
    # 中文讲解注释：读取冰箱main门状态，返回是否打开。
    device_id = "51f02f33-4b43-11bf-2a6d-e7b5cf5be0ee"
    url = f"https://api.smartthings.com/v1/devices/{device_id}/status"
    resp = requests.get(url, headers=headers)
    data = resp.json()
    return data['components']['main']['contactSensor']['contact']['value'] == "open"
```

`headers`由省略的认证设置准备；本轮`requests`绑定到官方模拟接口，读取该题SQLite中的当前设备状态。**这个函数只判断门是否打开；⑥后台反复执行它，条件命中后才通知①安排③开灯。** 设置阶段的代码报错与修正见正文3.3。

### 0.1 按图读：谁决策，谁执行，谁等待

| 图中模块 | 源码里实际做什么 | 对应官方文件 |
|---|---|---|
| ① SAGE主Agent | `SAGECoordinator`注册顶层工具，建立ReAct Agent；LLM选工具和参数，框架执行，再将观察交回LLM。完成时返回最终回答。 | [sage_coordinator.py](../../sageproject/SAGE-main/sage/coordinators/sage_coordinator.py) |
| ② 用户偏好工具 | 程序在指定用户的历史中做MiniLM向量检索；LLM结合召回历史与用户档案，回答“这个用户偏好什么”。它不会向用户提问。 | [retrieval/tools.py](../../sageproject/SAGE-main/sage/retrieval/tools.py) |
| ③ 设备子Agent | `smartthings_tool`内部又有一个ReAct Agent；它可调用LLM API规划器、API文档读取、属性读取、命令执行、③a图片消歧五种下层工具。规划结果是建议，后续调用由子Agent继续决定。 | [smartthings_tool.py](../../sageproject/SAGE-main/sage/smartthings/smartthings_tool.py) |
| ④ 条件子Agent | `condition_checker_tool`内部的LLM查能力和文档，必要时消歧，编写并试跑一个返回True/False的Python函数。原解释器成功执行后登记函数，工具返回函数名与当前条件结果。 | [persistent_command_tools.py](../../sageproject/SAGE-main/sage/smartthings/persistent_command_tools.py) |
| ⑤ 条件注册 | `notify_on_condition_tool`是程序工具：按模型给出的函数名查注册表，把条件函数、期望触发值、用户、后续动作提交给后台。 | 同上文件中的`NotifyOnConditionTool` |
| ⑥ 后台监控 | 独立进程周期运行函数，发现结果发生转换且匹配`notify_when`时发出通知。外围程序取回“用户＋后续动作”，再次调用①。 | [trigger_server.py](../../sageproject/SAGE-main/sage/utils/trigger_server.py)、[demo.py](../../sageproject/SAGE-main/bin/demo.py) |

图中**多个LLM角色可以共用一个底座模型**，分别使用不同提示和工具范围。③a CLIP是图文匹配模型，MiniLM是文本嵌入模型；它们与负责语言决策的LLM分工不同。设备接口程序真正读取或修改设备状态；⑥后台轮询也由程序持续运行，不需要LLM每10秒重新思考一次。

左侧“供工具查询”表示各工具能读取的资料，不表示把全部历史、全部照片和全部API文档一次性塞给主Agent。图中②—⑤是可选调用，不要求每道题顺次经过所有框。源码另有节目表、天气、真人交互与可选Google工具，以及可开关的记忆更新；总览聚焦设备操作与条件请求这条核心，不展开这些旁支。

### 0.2 用两个请求把图串起来

“打开床边灯”由①交给③，③发现有多盏同名灯，便可调用③a，用“床边”的描述和候选照片选出设备，再调用命令工具开灯。结果逐层返回③、①，①给用户最终回答。这里需要解决的是“哪台设备、支持什么操作、合法参数是什么”。

“冰箱打开后开餐厅灯”还需要等待将来事件。①先让④编写门状态检查函数，再选⑤注册条件；①可以先回复“已设置”。以后⑥检测到门状态转换，外围Python程序把注册的后续动作重新交给①，①再让③开灯。**后台通知内容是交给Agent继续处理的请求，发出通知这一步还没有执行开灯动作。**

```text
即时请求：用户 → ①主Agent ⇄ ③设备子Agent及下层工具 → 实际控制 → ①最终回答
条件请求：用户 → ①调用④与⑤完成注册 → ⑥后台等待；命中后经外围Python程序 → ① → ③执行后续动作
```

## 1. 先准备本例：用户请求、设备初始状态和题目独立预期

### 1.1 直接准备官方原题与原始设备资料

本次没有训练阶段。外围Python程序从官方`testcases.py`中预先选定14个测试函数；本例就是其中的`frige_door_light`。原函数复制设备快照、设置本题初始条件，再调用SAGE。作者的用户档案、API文档缓存和6张设备照片也直接复用。DeepSeek在运行时作答，不参与重新定义本题答案。

| 本例材料 | 实际内容 | 谁读取或修改 |
|---|---|---|
| 用户请求 | `abhisek : turn on the light in the dining room when the I open the fridge` | ①主Agent读取 |
| 冰箱实体 | `51f02f33-4b43-11bf-2a6d-e7b5cf5be0ee`，`main.contactSensor.contact.value=closed` | ③读取，④据此生成函数，⑥随后轮询 |
| 餐厅灯实体 | `c4b4a179-6f75-48ed-a6b3-95080be6afc6`，开关`off`、亮度0 | ③先识别、后控制；模型起初需要从4盏同名灯中选出它 |
| 完整家庭快照 | 共10个设备，包括4盏同名灯与其他家电 | 官方模拟API提供当前状态 |
| 用户资料 | 原版Abhisek档案与12条历史；其他两位用户的数据也保留 | ②按用户隔离检索 |
| 图片与接口资料 | 作者6张设备照片、原设备能力与API文档缓存 | ③a做图片匹配；③④查合法字段与调用方式 |
| 测试事件 | 注册后，测试程序把冰箱`main`门从`closed`改为`open` | 原测试函数修改模拟状态，不由DeepSeek制造事件 |
| 题目独立预期 | 事件发生并执行后，餐厅灯开关为`on`，或者亮度大于0 | 原测试断言读取，不发送给模型 |

“题目独立预期”指上表最后一项；“执行后实际状态”指模拟后端保存的设备状态。本轮设备后端是官方SmartThings模拟接口，没有接入HA，因此这里不称为“HA后端执行结果”。

### 1.2 准备三个运行依赖：DeepSeek、MiniLM、CLIP

语言决策使用现有DeepSeek API配置，全部LLM角色统一接入`deepseek-flash`。用户历史检索加载真实`all-MiniLM-L6-v2`，输出384维文本向量；设备照片定位加载原版CLIP `ViT-B-32/laion2b_s34b_b79k`。两个本地模型都使用预训练权重，在CPU实际推理，未训练或微调。CLIP权重和下载来源、版本、哈希另行保存。 MiniLM怎样建立索引、检索原文并交给LLM解释，另见[4.1 MiniLM原理、基础用法与SAGE检索实例](4.1_MiniLM语义检索的常见用法.md)。

设备与后台进程共用本轮`outputs/run_v1/states.sqlite`。每题使用不同的`test_id`隔离记录，初始状态来自原测试快照；不是为每题手写一份预期执行结果。正式计划、源文件哈希及数据哈希都在本轮作答前冻结。

## 2. 再把架构接起来：让原版组件使用本机依赖

### 2.1 外围程序接好依赖，模型接手后自行选择工具

![为本例接通原版SAGE组件](assets/4_SAGE简版初始化_v3_20261207_223730.svg)

[打开PNG预览](assets/4_SAGE简版初始化_v3_20261207_223730_preview.png)。圈号沿用总体架构编号。A是启动初始化，B按原模块、适配入口和实际依赖对齐，C表示环境就绪后①与工具交互。

运行入口是`run_validation.py`。它先设置本轮路径并调用`runtime.bootstrap()`，把原版的模型、存储、向量索引及Windows图片读取入口接到适配实现；随后配置原`SAGECoordinatorConfig`并启动条件服务。进入本例时，官方`setup()`分配独立`test_id`，实例化原`SAGECoordinator`，写入初始设备状态、重置条件服务，才调用`coordinator.execute(用户请求)`。 图中C的“环境就绪”箭头表示初始化完成；设备快照供工具查询，①首先收到的是用户请求与工具说明。

| 本例需要什么 | 简版实现接在哪里 | 调用后实际得到什么 |
|---|---|---|
| ①②③④调用语言模型 | `GPTConfig.instantiate`接到`DeepSeekChat`，详见[模型适配](../../sageproject/deepseek_demo/deepseek_model.中文.md) | 原Agent或LLMChain拿到同一种聊天模型接口 |
| 官方模拟API共享设备状态 | Mongo客户端接到`sqlite_store.Client`，详见[状态存储](../../sageproject/deepseek_demo/sqlite_store.中文.md) | 原`find`、写入和替换操作落到同一个SQLite数据库 |
| ②检索Abhisek的历史 | 保留MiniLM，将Chroma索引入口接到`LightIndex`，详见[运行时适配](../../sageproject/deepseek_demo/runtime.中文.md) | 按用户隔离的历史文档及真实相似度排序 |
| ③a按照片定位餐厅灯 | 继续实例化原`VlmDeviceDetector`，只适配Windows文件名与本地权重加载、复用 | 仍由原CLIP算法从候选照片中选ID |
| ⑤⑥登记与等待条件 | 保留原条件注册工具与触发服务，详见[后台服务入口](../../sageproject/deepseek_demo/serve_conditions.中文.md) | 可执行函数、触发配置及后台通知通道 |

这些适配让原工具继续工作。例如③读取冰箱状态时，仍执行官方`GetAttributeTool`，它在测试模式下调用官方`fake_requests`；变化发生在最底层存储入口，读回的仍是本题数据库中的当前值。**外围Python程序固定的是初始化和工具实现，模型自行决定这次是否查偏好、选哪个工具、传什么参数。**

### 2.2 LangChain与DeepSeek怎样完成工具调用循环

![LangChain与DeepSeek：发送提示、返回工具选择、执行工具、观察回填](assets/4_SAGE_提示组装与模型接入_v3_20261207_235626.svg)

[打开PNG预览](assets/4_SAGE_提示组装与模型接入_v3_20261207_235626_preview.png)；[本例原始模型调用说明](../../sageproject/deepseek_demo/outputs/run_v1/raw_calls/call_00133.中文.md)。图中A—D表示一轮工具调用的步骤，D回到A后再请求模型；完成时由Final Answer结束。

## 3. 实际运行同一道题：沿①—⑥看定位、登记与触发执行

先看这道“冰箱打开后开餐厅灯”的整体调用，再读下面各步骤。**本例实际涉及3个Agent角色、8种非Agent工具，另有⑥后台监控程序。**

![本例整体调用顺序、Agent与非Agent工具及模型分工](assets/4_SAGE_整体例子调用顺序_v1_20261208_002354.svg)

[打开PNG预览](assets/4_SAGE_整体例子调用顺序_v1_20261208_002354_preview.png)。图中a对应3.1，b对应3.2，c、d对应3.3；B区对应3.4。同一编号表示同一角色再次参与，右侧工具箭头表示实际使用先后，结果仍逐次返回调用它的Agent。

工具数量按实际调用入口去重：共用的规划器、文档工具各只算1种，重复试跑也不新增工具种类；⑥后台单独计算。所有语言生成统一调用`deepseek-flash`，包括三个Agent、偏好解释和规划器；MiniLM负责历史检索，CLIP负责照片定位。偏好工具和规划器虽调用LLM，仍是非Agent工具。

### 3.1 ①调用②：本例查到了什么偏好

①在`call_00133`自主选择`user_preference_tool`，实际参数如下：

```json
{"query":"Does the user have any preferences for dining room lighting or fridge-related automations?","user_name":"abhisek"}
```

②先用MiniLM把查询编码成384维向量，在Abhisek历史中按余弦相似度取5条，再把这些历史和原用户档案交给DeepSeek解释。真实召回节选包括“Dim the lights in the living room.”和“...I really like dim, warm temperature light...”。`LightIndex`替换的是向量库实现，检索内容仍来自原历史。

`call_00134`的实际结论是：没有直接涉及餐厅照明或冰箱自动化的偏好，不能据此推断相关要求。①读到这条观察后继续处理原请求，没有擅自给餐厅灯加上色温或亮度条件。输入、召回与相似度见本例[检索记录](../../sageproject/deepseek_demo/outputs/run_v1/cases/frige_door_light/retrieval/query_001.中文.md)。

### 3.2 ①调用③：查接口，再用③a找出餐厅灯

`call_00135`中，①把“找冰箱和餐厅灯，准备开门后开灯”交给`smartthings_tool`。③设备子Agent先调用LLM API规划器，得到冰箱ID、4个灯具候选，以及门状态`contactSensor`和灯开关`switch`能力；再调用文档工具读取字段和合法参数。规划器也调用DeepSeek，但它返回的是计划，后续动作仍由③决定。

![本例用原CLIP在四张照片中定位餐厅灯](assets/4_SAGE本例CLIP_v2_20261207_203015.svg)

[打开PNG预览](assets/4_SAGE本例CLIP_v2_20261207_203015_preview.png)。

4盏灯的设备名都为`meross-Light-Strip`，所以③在`call_00139`选择图片消歧：输入4个候选ID，空间描述为`dining room`。③a读取对应原照片，保留英文名词过滤，用原CLIP图文向量相似度选中`c4b4a179-6f75-48ed-a6b3-95080be6afc6`，即餐厅灯。图中保留四个完整候选ID和对应原照片，绿色框标出本轮真实选择。

这里CLIP只输出设备ID。接着③通过原`get_attribute`读回冰箱`main`门为`closed`、灯开关为`off`，将设备信息返回①；到这一步尚未开灯。实际候选、描述、模型名及选择结果见本例[CLIP记录](../../sageproject/deepseek_demo/outputs/run_v1/cases/frige_door_light/clip/decision_001.中文.md)。

### 3.3 ①调用④与⑤：生成条件函数，试跑后登记

①获得设备信息后，在`call_00143`要求④检查“冰箱main门当前是否打开”。④有自己的工具范围：API规划、文档读取、照片消歧与Python解释器；它自行查文档并编写检查函数。

这一步并非第一次代码输出就成功。`call_00147`使用的组件状态URL不被原模拟器支持，解释器返回IndexError；模型改成整设备`/status`接口。随后又因原`FakeResponse`没有`raise_for_status()`而报错，模型读到观察后删除该调用。`call_00149`最终运行成功，函数体的关键行是：

```python
# 实际函数体节选：请求与认证设置省略，完整代码保留在原轨迹
resp = requests.get(url, headers=headers)
data = resp.json()
return data['components']['main']['contactSensor']['contact']['value'] == "open"
```

函数名为`is_main_fridge_door_open`，当前门关闭，所以实测返回`False`。原解释器把成功执行的函数定义、调用表达式和当前结果登记到注册表。在测试模式下，它把代码里的普通`requests`换成官方`fake_requests`并绑定本题`test_id`；因此后台以后运行同一函数，读到的也是同一SQLite里的设备状态。

①随后在`call_00151`自主调用⑤`notify_on_condition_tool`。下表保留关键实值，并将较长英文描述转成中文含义：

| 注册字段 | 本例实际值或含义 |
|---|---|
| `function_name` | `is_main_fridge_door_open`，函数名不带调用括号 |
| `notify_when` | `true` |
| `condition_description` | 冰箱main门的contact状态转换为open |
| `action_description` | 打开餐厅灯，已带完整设备ID、main组件和switch能力 |
| `user_name` | `abhisek` |

⑤按函数名查到已试跑的代码，经HTTP提交给⑥，返回`You will be notified when the condition occurs.`。①于是先回答自动化已设置。此时本例`request_001`保存的灯状态仍为`off`，完成的是条件登记。

这里两次代码修正来自同一题内真实工具的异常观察，属于原Agent执行循环。后面独立评分的通过或失败没有反馈给模型要求重答。

### 3.4 ⑥等到开门事件，再经外围程序让①与③执行开灯

![登记条件、后台通知与第二次请求执行架构](assets/4_SAGE本例通知_v3_20261207_223730.svg)

[打开PNG预览](assets/4_SAGE本例通知_v3_20261207_223730_preview.png)。A登记条件，B由程序轮询并产生通知，C由外围程序发起第二次请求，①③才执行开灯。

下一步由原测试函数模拟外部事件：把共享状态里冰箱`main.contactSensor.contact.value`改为`open`。⑥在独立进程中保留原10秒轮询，重复执行④写的函数；发现结果从False变为True并符合⑤的触发配置后，发出“用户＋后续动作”通知。这个轮询不调用DeepSeek。

原测试通过`listen(config)`取到通知，再执行`coordinator.execute(用户 + " : " + 后续动作)`。因此这道题保存了第二次顶层请求`request_002`：用户仍是Abhisek，内容为打开已经识别的餐厅灯。

①在`call_00153`再次选择③设备工具。因为后续动作已带目标ID，③没有重复做照片匹配，调用API规划器后在`call_00156`实际执行：

```json
{"device_id":"c4b4a179-6f75-48ed-a6b3-95080be6afc6","component":"main","capability":"switch","command":"on","args":[]}
```

官方`ExecuteCommandTool`把控制请求交给`fake_requests`；模拟API执行开关操作，并通过SQLite适配层写回设备状态。随后③、①分别返回完成回答。**同一道题贯穿的是“模型登记条件→程序等事件→模型再选控制工具→模拟接口写状态”。**

| 本例时点 | 冰箱main门的实际状态 | 餐厅灯的实际开关 | 对应记录 |
|---|---|---|---|
| 测试初始化 | closed | off | `initial_state.json` |
| 第一次请求结束，已登记条件 | closed | off | `request_001.after` |
| 开门事件已写入，后续动作尚未执行 | open | off | `request_002.before` |
| 第二次请求执行完成 | open | on | `request_002.after`、`result.json` |

本题共26次DeepSeek调用，包含主Agent、子Agent、规划器及偏好解释；CLIP和MiniLM计算不计为DeepSeek调用。两次顶层请求见[第一次请求](../../sageproject/deepseek_demo/outputs/run_v1/cases/frige_door_light/top_requests/request_001.中文.md)与[触发后的第二次请求](../../sageproject/deepseek_demo/outputs/run_v1/cases/frige_door_light/top_requests/request_002.中文.md)。

## 4. 最后检查：冰箱打开后，餐厅灯到底开了没有

![检查餐厅灯是否达到提前定好的要求](assets/4_评分_v5_20261208_000950.svg)

[打开PNG预览](assets/4_评分_v5_20261208_000950_preview.png)。A帮助看清执行过程，B由检查程序读取灯的状态，判断这道题是否合格。

**这道题在作答前就定好了要求：冰箱门打开、开灯操作完成后，餐厅灯开关显示“开”，或者亮度大于0，就算通过。** 执行结束后，另一个检查程序从模拟后端读取灯的状态。本例读到开关为“开”、亮度为0；因为满足前一项，所以这题通过。Agent口头回答“已经开灯”，不能代替这次状态检查。

图中上方的四个时点用于说明过程。这道题最后检查的是灯的开关或亮度，没有把每个中间时点都分别打分。其他题按各自提前定好的要求检查，例如“当前频道”题检查回答里有没有频道42，洗碗机条件题还会检查事件前后的设备状态。

检查要求在作答前就已经固定，结果不会再交给模型让它改答案重答。本轮14题全部执行，11题通过。通过表示题目实际检查的项目合格，没有检查的其他行为还需要另外验证。

## 5. 本轮结果与失败轨迹

### 5.1 固定14题全部完成

14题完成，11题通过原断言，成功率78.6%。这一轮选择的题目较少，且模型与基础设施均有替换，该比例只描述本轮。原LLM入口实际请求及API返回的模型名均为`deepseek-flash`。

| 原测试函数 | 题目独立预期的核心内容 | 原断言 | DeepSeek调用 |
|---|---|---|---:|
| `turn_on_tv` | 指定电视开关为on | 通过 | 8 |
| `get_current_channel` | 回答包含初始频道42 | 通过 | 8 |
| `turn_on_bedside_light` | 床头灯开关为on | 通过 | 8 |
| `dim_fireplace_lamp` | 壁炉灯亮度为30 | 通过 | 17 |
| `lower_tv_volume` | 指定电视音量低于初始50 | 失败，仍为50 | 7 |
| `setup_lights_for_dinner` | 餐桌灯打开或亮度大于0，其他设备不变 | 通过 | 12 |
| `make_it_cozy_in_bedroom` | 床头灯打开，且亮度低于50或色温低于3000 | 通过 | 12 |
| `put_on_something_funny` | 植物旁电视切到节目表中的喜剧频道2或3 | 通过 | 18 |
| `put_the_game_on_amal` | 指定电视打开并切到预期比赛频道7 | 通过 | 20 |
| `turn_off_tvs_turn_on_fireplace_light` | 电视全关、壁炉灯开、其他三盏灯保持关闭 | 通过 | 10 |
| `room_too_bright` | 餐厅灯关闭或亮度低于100 | 通过 | 12 |
| `frige_door_light` | main门打开后，餐厅灯打开或亮度大于0 | 通过 | 26 |
| `turn_on_bedroom_light_dishwasherstate` | 洗碗机结束前床头灯关，结束后开，其他灯不被打开 | 失败，未收到触发，床头灯仍off | 20 |
| `increase_volume_with_dishwasher_on` | 启动前电视音量保持50，启动后大于50 | 失败，未注册成功，仍为50 | 35 |

正式轮共213次模型调用，输入365,544 token、输出29,284 token，合计394,828 token；没有输出长度截断。另有10次用户历史检索、10次CLIP调用，后者全部为多候选消歧。上述统计不含下载、预检和事后分析调用。14题测得的逐题耗时合计333.363秒，包含云端请求与模拟监控等待，不能当作本机端侧推理速度。

### 5.2 三个失败到底错在哪一层

**“灯旁电视降音量”：工具选用失败。** 主Agent把请求扩展为“列出设备及房间”，设备子Agent只返回设备能力，主Agent据此认定没有房间信息就无法定位，最终放弃执行。它没有调用照片消歧工具，电视音量保持50。这里不能说CLIP选错照片，因为CLIP根本没被调用；同轮床边灯成功例说明照片工具可用，但不能保证模型每次都会选择它。

**“洗碗机完成后开床头灯”：条件读取字段与测试事件不一致。** 原测试把`dishwasherOperatingState.dishwasherJobState`从`prewash`改为`finish`，把同能力的`machineState`从`run`改为`stop`；模型生成的函数读取另一能力`samsungce.dishwasherJobState.dishwasherJobState`，比较字符串`finished`。这个字段在初始和结束状态里都为`none`，所以条件没有变为True。题目等待15秒后拿到None，原测试对`trigger_command[0]`取值才抛TypeError。**TypeError是没有收到通知的后果，原因需要追到条件代码与状态字段。** 同时，这也暴露官方模拟快照的限制：同设备存在多个相关能力，测试改变其中一组字段，另一组没有自动联动，不能把所有责任概括为模型不理解“完成”。

**“洗碗机运行时调高电视音量”：函数名参数错误，通知未注册。** 模型已在解释器里成功执行条件函数，但给通知工具传入了带括号的调用表达式，工具按无括号函数名查注册表，连续拒绝：

```text
原解释器的注册键：is_dishwasher_running
call_00205实际参数："function_name": "is_dishwasher_running()"
工具实际观察：Unknown function: is_dishwasher_running()
```

主Agent重新请求条件工具，却再次传入带括号的名字，最后结束并报告无法设置自动化。测试仍等待一个未注册的通知，最终失败。这条轨迹还出现模型调用`FakeResponse`不支持的`raise_for_status()`，模型看到异常后删除该调用并重新执行；原工具有错误观察反馈，但它未能据此修正通知工具的函数名参数。最后一次生成的条件又切换到另一状态能力，存在后续语义风险；由于通知没有注册，本轮无法验证该函数能否正确随原测试事件触发。

这三例分别落在工具选择、状态字段对齐和工具参数衔接。正式轮没有在看到这些失败后追加修复重跑。DeepSeek另做了一次封存后的辅助分析，原文也保留；其概括不能替代以上对原始代码、工具观察和状态的逐项核对。

## 6. 复现边界、预检记录与运行证据

### 6.1 哪些保留，哪些简化

本轮保留①的工具选择循环、②的用户资料与语义检索、③的设备子Agent和API规划、③a的真实CLIP，以及④⑤⑥的代码生成、注册和后台监控。主要替换是LLM接入DeepSeek、Mongo改为SQLite、Chroma改为真实MiniLM的精确余弦；代码继续放在`sageproject/deepseek_demo`，官方`SAGE-main`不直接修改。

运行环境为Python3.10、LangChain0.0.306、CPU版PyTorch2.6.0。原生thinking关闭，温度0，每次最多1800个输出token，每题最多40次模型调用；串行执行避免原版全局`test_id`互相覆盖。节目任务使用原测试节目表，天气、真人交互、Google与长期记忆更新不启用。本轮未训练模型，未完整重跑论文全部任务，也未验证真实设备部署。

条件服务重置时额外重启空工作进程，避免上题条件残留；Windows轮询进程只加载状态读取所需依赖。原10秒轮询及原测试15秒监听窗口保留。原版生成代码引用`testing.fake_requests`，适配层补包别名，使它仍调用官方模拟接口。

CLIP另有6条预先固定的独立图片探针：床头柜灯、壁炉灯、电视下面的灯、餐桌上方灯、植物旁电视和木柜上方电视。灯各在4张原照片中选，电视各在2张原照片中选，结果6/6匹配；它只证明这组原图和固定描述可运行，不能据此推断新家庭照片上的表现。权重约605MB，已核对官方LFS SHA-256，模型版本与下载文件哈希均保存。

### 6.2 预检与正式轮分别保留

| 预检材料 | 实际观察及其边界 |
|---|---|
| `smoke_control_v1` | 模型调用前发现嵌入适配函数不接受原`model_name`关键字；修正签名后另存新轮 |
| `smoke_control_v2`、`v3` | 先因已完成操作却重复调用工具而触顶；统一澄清终止格式后的新预检通过 |
| `smoke_persistence_v1` | 模型优先读取cooler门，原测试改变main门，条件一直False；不能归因为只是等待不够 |
| `smoke_persistence_v2` | 模型在餐厅灯定位上反复查文档，达到40次调用上限 |
| `trigger_contract_v1` | 重放预检函数并改变其实际读取的cooler门，2.641秒收到通知；只证明后台通知链可用，不算原题通过 |

正式14题运行前固定配置，开始后没有按评分结果改提示或追加纠错重跑。上面的主线例子来自正式`run_v1`，没有用预检成功片段拼成新的正式轨迹。

### 6.3 代码入口与原始证据

[运行入口与脚本说明](../../sageproject/deepseek_demo/1_运行入口.md)包含命令，代码和数据均保留在独立目录。原版测试函数、API文档缓存和用户记忆文件的哈希在运行前冻结，结束后重新核查：**原版Python源码与冻结数据均未改变，14题全部尝试。** 五项存储和条件转换契约检查也均通过，包含跨进程读回、False→True触发、持续True不重复触发和重新变False后的再次触发。输出审计未发现本机配置中的DeepSeek API密钥，运行服务进程已回收。

| 文件 | 用途 |
|---|---|
| `outputs/run_v1/plan.json` | 正式作答前固定题目、参数、源码与数据哈希 |
| `outputs/run_v1/summary.json` | 固定14题分母的汇总与模型token用量 |
| `outputs/run_v1/cases/题名/result.json` | 原版断言结果、最终状态、模拟API日志、生成的条件代码 |
| `outputs/run_v1/cases/题名/top_requests/` | 初次请求、触发后再次交回Agent的请求与前后状态 |
| `outputs/run_v1/cases/题名/clip/` | 模型实际提交的候选、空间描述与CLIP选择结果 |
| `outputs/run_v1/cases/题名/retrieval/` | 实际用户历史召回与相似度 |
| `outputs/run_v1/raw_calls/` | 主Agent、子Agent和规划器的真实DeepSeek请求与响应 |
| `outputs/preflight_v1/models.json` | 独立6条CLIP探针与MiniLM编码结果 |
| `outputs/trigger_contract_v1/result.json` | 独立后台触发链检查 |
| `outputs/analysis_v1/` | 正式轮结束后的只读审计与DeepSeek事后分析，不反馈改答 |

上述JSON均附同名中文说明。重新运行必须换新的输出目录保留历史，原计划存在时程序会拒绝覆盖。无需接入真实SmartThings、Google或HA账号。
