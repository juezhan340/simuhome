# 评分后的补充覆盖复核

最后修改：2026-11-28 18:38（Asia/Shanghai）

职责：针对原场景中多传感器取相同值的薄弱覆盖，补充异构平均/最大/最小/差值/投票、分散功率，以及同刻事件。输入是原冻结题目、家庭、已生成代码与原独立规格解释器，输出supplemental_cases.json和supplemental_review.json。

先保存补充输入再执行，不改原271场景和94%正式记录，不发送API、不修正模型答案。该复核明确属于评分后的诊断；原数据与评分代码哈希仍校验不变。命令：python homegenii_lite_demo/benchmark_extra_checks.py --output homegenii_lite_demo/outputs/benchmark50_20261128。
