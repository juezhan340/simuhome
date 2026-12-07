# 本地Qwen3-0.6B关闭thinking的50题结果

最后修改：2026-11-28 19:41（Asia/Shanghai）

模型为本地Q4_0 GGUF，RTX5060 Laptop GPU Vulkan后端，5槽并发；模型文件和关闭思考验证见server_configuration与non_thinking_verification。

原271场景下首次5/50（10.0%），仅静态修正后5/50（10.0%）；DeepSeek原基线47/50（94%）。50个首轮提示完全一致，参考和判据不变。

|任务族|题数|首次通过|静态修正后通过|
|---|---:|---:|---:|
|threshold|5|0|0|
|schedule|5|4|4|
|mode_group|5|0|0|
|mode_branch|5|0|0|
|duration|5|0|0|
|cooldown|5|0|0|
|sequence|5|0|0|
|double_event|5|0|0|
|aggregate|5|1|1|
|power|5|0|0|

## 逐题结果

|题号|首次|静态修正后|轮数|耗时/秒|
|---|---|---|---:|---:|
|[Q001](answers/Q001.中文.md)|False|False|1|48.86|
|[Q002](answers/Q002.中文.md)|False|False|3|115.58|
|[Q003](answers/Q003.中文.md)|False|False|3|54.13|
|[Q004](answers/Q004.中文.md)|False|False|3|56.29|
|[Q005](answers/Q005.中文.md)|False|False|3|110.12|
|[Q006](answers/Q006.中文.md)|True|True|1|6.71|
|[Q007](answers/Q007.中文.md)|True|True|1|7.61|
|[Q008](answers/Q008.中文.md)|True|True|1|8.28|
|[Q009](answers/Q009.中文.md)|True|True|1|7.03|
|[Q010](answers/Q010.中文.md)|False|False|1|7.27|
|[Q011](answers/Q011.中文.md)|False|False|3|15.64|
|[Q012](answers/Q012.中文.md)|False|False|3|22.46|
|[Q013](answers/Q013.中文.md)|False|False|1|5.64|
|[Q014](answers/Q014.中文.md)|False|False|1|6.31|
|[Q015](answers/Q015.中文.md)|False|False|1|6.21|
|[Q016](answers/Q016.中文.md)|False|False|3|16.61|
|[Q017](answers/Q017.中文.md)|False|False|3|15.42|
|[Q018](answers/Q018.中文.md)|False|False|1|5.21|
|[Q019](answers/Q019.中文.md)|False|False|3|13.83|
|[Q020](answers/Q020.中文.md)|False|False|3|14.66|
|[Q021](answers/Q021.中文.md)|False|False|3|13.84|
|[Q022](answers/Q022.中文.md)|False|False|1|4.10|
|[Q023](answers/Q023.中文.md)|False|False|1|6.70|
|[Q024](answers/Q024.中文.md)|False|False|3|14.29|
|[Q025](answers/Q025.中文.md)|False|False|3|14.43|
|[Q026](answers/Q026.中文.md)|False|False|1|6.10|
|[Q027](answers/Q027.中文.md)|False|False|3|12.96|
|[Q028](answers/Q028.中文.md)|False|False|1|5.48|
|[Q029](answers/Q029.中文.md)|False|False|1|6.11|
|[Q030](answers/Q030.中文.md)|False|False|1|6.44|
|[Q031](answers/Q031.中文.md)|False|False|3|14.80|
|[Q032](answers/Q032.中文.md)|False|False|3|20.86|
|[Q033](answers/Q033.中文.md)|False|False|3|14.81|
|[Q034](answers/Q034.中文.md)|False|False|3|28.56|
|[Q035](answers/Q035.中文.md)|False|False|3|13.85|
|[Q036](answers/Q036.中文.md)|False|False|3|16.94|
|[Q037](answers/Q037.中文.md)|False|False|3|26.36|
|[Q038](answers/Q038.中文.md)|False|False|1|7.49|
|[Q039](answers/Q039.中文.md)|False|False|3|18.90|
|[Q040](answers/Q040.中文.md)|False|False|3|17.22|
|[Q041](answers/Q041.中文.md)|False|False|1|5.79|
|[Q042](answers/Q042.中文.md)|False|False|1|7.30|
|[Q043](answers/Q043.中文.md)|True|True|1|9.99|
|[Q044](answers/Q044.中文.md)|False|False|1|6.47|
|[Q045](answers/Q045.中文.md)|False|False|3|14.83|
|[Q046](answers/Q046.中文.md)|False|False|1|7.12|
|[Q047](answers/Q047.中文.md)|False|False|1|7.23|
|[Q048](answers/Q048.中文.md)|False|False|1|7.65|
|[Q049](answers/Q049.中文.md)|False|False|1|6.23|
|[Q050](answers/Q050.中文.md)|False|False|1|6.14|

生成和验收并发总耗时181.39秒；单题包含本机服务排队，不代表单请求独占速度，也不代表手机或Jetson性能。截断调用2次，HTTP失败0次；所有原始响应保留在raw_calls。原271场景存在已知Q021生命周期漏测，额外诊断单独保存，不修改或抬高主成绩。
