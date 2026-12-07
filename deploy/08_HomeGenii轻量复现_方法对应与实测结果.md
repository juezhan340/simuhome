# 08：HomeGenii轻量复现——完整流程、HA原生部署与实测结果

最后修改：2026-11-27 23:19（Asia/Shanghai）

**本次已补齐真正的HA执行链路：启用官方`python_script`集成，真实模型生成自动化配置与Python脚本，检查并批准后分别安装，由HA触发自动化、执行脚本，再经MQTT控制SimuHome，最后双端回读。** 四轮事件触发全部通过，另完成一次真实时钟触发验收；代码位于[homegenii_lite_demo](../homegenii_lite_demo/01_运行说明.md)。

上一版只在自写解释器里运行脚本，再把一个设备动作交给HA，没有完成论文目标平台的原生部署。那一版应视为生成与回放的调试环境。下面以这次实际部署和执行的结果为准，浏览器页面仅作为可选审阅辅助。

## 1. 论文流程保留了哪些模块

依据是本地[HomeGenii全文](<../finally new paper/论文/1111_规则相关的论文/06_HomeGenii_IMWUT-2026_中文.txt>)的§2.1、§5及§6.1。论文为[Retrieval-augmented Generation of Enhanced Trigger-action Programming Rules in Smart Home](https://doi.org/10.1145/3789673)，IMWUT 2026。作者[公开仓库](https://github.com/universeMorn/HomeGenii)提供部分聚类、检索、压缩代码和规则样例，未提供完整可直接启动的部署系统；固定版本与原始规则文件见[来源说明](../homegenii_lite_demo/reference/01_来源与论文实现对照.md)。

```text
准备阶段：25份专家示例 → 行为/词汇相似度融合 → 聚类 → 训练查询分类器和检索索引
                                           ↓
用户需求 → 路由到前三簇 → 检索参考规则 ────────┐
当前HA → 查询真实实体、状态和名称 → 家庭上下文 ─┤
                                           ↓
参考代码AST压缩 → 真实LLM生成两份产物及意图/计划
    → 结构、实体、调用限制检查 → HA容器内官方脚本编译检查
    → 错误反馈给同一真实模型，最多三轮 → 审阅候选并记录批准
                                           ↓
补齐官方python_script集成 → 分别安装自动化配置与Python脚本
    → 官方reload发现脚本服务 → HA原生触发器唤醒自动化
    → actions调用python_script → 脚本读取真实状态、循环和分支控制
    → HA设备服务 → MQTT → SimuHome → 双端回读、保存证据、恢复设备
```

| 论文中的作用 | 本次轻量实现 | 实现边界 |
|---|---|---|
| 规则库与目标分类 | 安全、效率、健康、个性化四类目标，25份独立专家示例；五种控制模式各5条 | 保留模式参考，不重建论文101条完整规则库 |
| 语义聚类与查询分类 | AST行为计数＋字符TF-IDF融合，KMeans聚类，LogisticRegression路由 | 用轻量模型替代BERT/GNN/DMM，未复现论文权重 |
| 规则检索与家庭上下文 | 前三簇检索两份示例；从当前HA读取本例所需五个真实实体 | 本例限定客厅四开关与PM10，不做任意家庭实体发现 |
| 压缩增强 | AST去注释、去冗余格式，检查压缩前后AST相同 | 保留程序结构；未实现论文全部压缩变换 |
| 生成与纠错 | 真实DeepSeek生成原生automation＋Python源码，检查错误回送模型 | 无fixture兜底；提示词约束本例支持的原生API |
| 检查与意图核对 | intent/plan/源码候选、接口约束、官方RestrictedPython编译、批准记录 | CLI可先生成后审阅；平台检查仍不能保证任意意图正确 |
| 部署与运行 | 官方`automation`＋官方`python_script`，HA原生事件及真实时钟触发 | 依据论文目标平台实现部署器，作者自己的安装代码未完整披露 |
| 执行结果验证 | 脚本返回结果、原生完成事件、HA实体与SimuHome属性独立回读 | 验收后恢复四台设备，保留产物并停用演示自动化 |

关键组件都已在这一条简化链路里实际起作用：检索材料进入生成提示，当前HA提供实体上下文，检查错误进入模型下一轮输入，生成的文件由HA加载，触发与设备执行都发生在现有HA/SimuHome后端。

## 2. 两份产物怎样交给HA

示例需求是：“每天23点关闭客厅电视和主灯，开启侧灯；读取客厅PM10，大于75就开净化器，否则关闭。”为了立即验收同一脚本，额外配置一个专用事件触发器，可传入不同阈值。**设备读数始终读取现有HA传感器，没有伪造PM10数值。**

```text
产物1：HA自动化，配置ID = homegenii_native_night_v1
  triggers：每天23点，或homegenii_native_request事件
  conditions：[]，不增加整轮筛选
  actions：调用python_script.homegenii_native_night，传入threshold
                       ↓
产物2：D:\homeassistant\config\python_scripts\homegenii_native_night.py
  循环关闭电视与主灯 → 开启侧灯 → 读取PM10 → 比较阈值 → 开/关净化器
                       ↓
  hass.services.call("switch", "turn_on"或"turn_off", {"entity_id":具体实体}, blocking=True)
                       ↓
  当前HA的MQTT设备服务 → SimuHome设备属性实际变化
```

两份产物分别保存。自动化由官方`automation`加载，脚本由官方`python_script`扫描注册为同名服务。[Python Scripts官方文档](https://www.home-assistant.io/integrations/python_script/)明确提供目录发现、脚本输入`data`、返回`output`及`python_script.reload`机制。

**源码文件的保存由本地部署器完成。** 当前HA没有一个通用REST“上传Python源码”入口供这里直接使用，所以我们把文件写入HA已绑定的本机配置目录，再调用官方reload。自动化配置通过当前HA自带的配置入口保存并加载。部署器是我们写的，后续的服务注册、触发、沙箱执行与设备调用均由HA官方能力承载。

模型生成的脚本直接使用HA提供的`hass / data / output / logger`，不再依赖旧Demo的`devices / memory / home.weather()`。其中实际生成的核心片段为：

```python
# 中文：逐一关闭实际存在的电视与主灯。
for entity_id in ['switch.simuhome_living_room_tv', 'switch.simuhome_living_room_main_light']:
    hass.services.call('switch', 'turn_off', {'entity_id': entity_id}, blocking=True)

# 中文：读取调用参数；完整脚本另含PM10读取、无效值跳过、侧灯开启和两个净化器分支。
threshold = float(data.get('threshold', 75))
```

完整[实际部署脚本及中文注释](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/script.py)、[自动化配置中文展开](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/automation.中文.md)均已留档。部署器只补入阈值传递、脚本响应捕获和完成事件，方便独立验收；设备循环与空气判断来自真实模型输出。

## 3. 这次实际验证到了哪里

### 3.1 集成、真实生成与检查纠错

当前HA版本为`2026.6.4`。首次启用前备份了`configuration.yaml`，加入`python_script:`，官方配置检查返回`valid`后重启HA；随后确认组件已加载，安装生成脚本并reload后，`python_script.homegenii_native_night`确实出现在服务列表。原有HA配置内容与既有普通净化器规则均保留。

扩充到25条后重新用真实`deepseek-flash`生成，关闭thinking，第一轮即通过静态检查、官方编译和实际HA验收；本轮模型请求耗时3.1514秒。早期8条库版本曾人工注入`switch.nonexistent`并验证两轮反馈修正，记录保留在[历史纠错记录](../homegenii_lite_demo/outputs/native_ha_20261127/generation.中文.md)。这些云端请求时间不代表手机或Jetson推理速度，人工注错也不代表自然错误率。

对应记录：[25条库生成与检索记录](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/generation.中文.md)、[批准记录](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/approval.中文.md)、[双产物部署与配置回读](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/deployment.中文.md)。

### 3.2 原生事件触发：四轮全部通过

每轮先把四台设备设成预期结果的反面，再发专用HA事件。独立观察者事先订阅完成事件；只有HA执行完自动化中的脚本调用并拿到脚本`output`，后续动作才发出本轮完成事件。随后分别检查HA实体状态与SimuHome设备属性，避免设备原本处于目标状态造成假阳性。

| 验收轮次 | HA实际PM10 | 传入阈值 | 净化器结果 | 电视／主灯／侧灯 | 双端回读 |
|---|---:|---:|---|---|---|
| 不传参数，使用默认值 | 25 | 75 | 关闭 | 关／关／开 | 全部通过 |
| 覆盖开启分支 | 25 | 24 | 开启 | 关／关／开 | 全部通过 |
| 等于阈值边界 | 25 | 25 | 关闭 | 关／关／开 | 全部通过 |
| 小于阈值分支 | 25 | 26 | 关闭 | 关／关／开 | 全部通过 |

这四轮**没有调用`automation.trigger`，没有直接调用生成脚本服务，也没有把脚本解析成动作再由外部代发**。触发、脚本执行和设备调用均在HA内部完成。事件触发至四设备双端验收约1.004—1.006秒，属于本机部署后的执行阶段，不包含前面的模型生成。

完整[四轮原生事件、脚本响应、设备变化与恢复记录](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/native_verification.中文.md)。

### 3.3 真实时钟触发、回归测试与当前保留状态

另外临时把同一条自动化的time设到约12秒后，**不发送触发事件，等待HA自己的时钟唤醒规则**，检查默认阈值、脚本返回结果和四设备双端变化，随后恢复每天23点的原始配置。实际触发时间为本机`2026-11-27 23:15:00`，结果见[真实时钟验收](../homegenii_lite_demo/outputs/native_ha_25rules_20261127/clock_verification.中文.md)。这验证了time触发器的实际调度路径，未等待日常23点执行。

自动测试为**64 passed**，包含25条参考规则的行为回归、原生接口约束及顺序、超时、冷却、投票等反例；参考规则在独立模拟器中为25/25通过。历史8个真实生成请求7个通过；失败的事件序列候选仍保留在[原始记录](../homegenii_lite_demo/outputs/llm_additional/sequence.中文.md)，没有用预设答案替换。25条库覆盖与历史八场景生成记录均不代表25条全部原生部署；本轮实际原生部署仍是夜间设备与空气联合任务。

当前官方集成与生成脚本保留，演示自动化保留但处于关闭状态；四台设备均已恢复为验收前的`on / true`，PM10维持25。既有普通净化器自动化仍启用。需要日常执行时可启用演示自动化，本轮验收结束后将它关闭。

## 4. 运行入口与复现范围

从项目根目录运行即可，不需要打开浏览器。第一次使用选择新的输出目录，生成后可查看意图、计划和完整候选，再用同一目录批准部署：

```powershell
python homegenii_lite_demo/run_native_demo.py --output homegenii_lite_demo/outputs/native_new
python homegenii_lite_demo/run_native_demo.py --output homegenii_lite_demo/outputs/native_new --resume --approve
python -m pytest homegenii_lite_demo/tests -q
```

加入`--inject-error`可以重测人工故障与真实模型反馈纠错。已有本机HA凭据和模型配置只读，凭据不会复制进产物。首次批准部署会检查集成，必要时备份配置、官方校验、重启并确认加载；后续复跑复用官方集成。部署脚本和自动化有固定专用名称，替换已有演示产物前保存备份。

| 关键代码 | 职责 |
|---|---|
| [core.py](../homegenii_lite_demo/core.中文.md)、[fixtures.py](../homegenii_lite_demo/fixtures.中文.md) | 专家示例、索引、分类检索与AST压缩 |
| [model_client.py](../homegenii_lite_demo/model_client.中文.md) | 真实模型请求与反馈，不在失败后自动回退fixture |
| [native_ha.py](../homegenii_lite_demo/native_ha.中文.md) | 真实HA上下文、原生产物检查、集成补齐、安装、事件/时钟验收与恢复 |
| [run_native_demo.py](../homegenii_lite_demo/run_native_demo.中文.md) | 从生成、审阅到批准部署、实际执行的命令行入口 |
| [runtime.py](../homegenii_lite_demo/runtime.中文.md)、旧界面 | 独立模拟回归与辅助审阅，本次原生执行不依赖它们 |

本次完成的是**一条保留关键组件的轻量完整部署流程**。25条完整规则和真实检索例子见[09文档](09_HomeGenii核心接口与Agent组件说明.md)。聚类检索使用小规则库，家庭上下文范围和验收任务均受限；没有复现论文的大规模准确率、原神经网络权重、用户研究或全部增强规则模式。当前真实模型仍在云端，HA与SimuHome在本机；没有据此声称已经完成端侧模型部署。作者未披露的具体部署器实现仍保持未知。
