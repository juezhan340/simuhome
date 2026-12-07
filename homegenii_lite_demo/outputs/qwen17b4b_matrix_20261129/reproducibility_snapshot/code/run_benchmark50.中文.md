# run_benchmark50

最后修改：2026-11-28 18:35（Asia/Shanghai）

职责：先调用DeepSeek构建50条共享参考规则与50道问题，完成并冻结后，再用DeepSeek逐题检索参考、生成程序并执行评测。

输入：--output输出目录、--stage build/evaluate/all、--workers并发数；默认从本Demo.env读取凭据。输出：构建原始API记录、reference_library.json、questions.json、worlds.json、冻结manifest、50份独立回答与汇总。每份JSON都有同名中文说明，原始凭据不进入产物。

调用顺序：100个独立构建请求按需反馈修正 → 50参考和50问题全部成功才冻结 → 在50参考上建5簇索引 → 每题检索两条 → 实际模型生成 → 静态失败最多修正两次 → 独立场景判定。语义失败直接计错，不把测试答案回送模型。首次和静态修正后准确率分开报告。

运行：python homegenii_lite_demo/run_benchmark50.py --output homegenii_lite_demo/outputs/benchmark50_20261128 --stage build；随后同目录--stage evaluate。中断后原目录续跑会复用已完成记录，评测前后检查冻结哈希。

边界：规格和测试器由框架预先定义，问题和参考源码由API生成。使用同一模型构建与解题、同任务族的参数化分离，只是合成先导实验，不证明真实用户泛化，也不等于50题HA原生部署。

构建记录保留实际system/user提示和每轮API返回；参考源码的修正允许使用构建期规格和失败场景。待测阶段单独发起无历史会话请求，不携带这些构建记录。

构建提示明确不得新增通知，持续时长由for_seconds实现；冻结清单同时记录规格解释器、runtime和检索代码哈希，评测前后校验。

构建失败项续跑前，将原完整记录另存construction/history；冻结前重验全部参考源码，清理旧记录中非通知任务的无效notification注释，同时在manifest声明构建期调整。原API记录不修改。

问题目录显示每题4—7场景；目录说明修正不改变冻结题目、家庭和行为判据。
