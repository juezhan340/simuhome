最后修改：2026-12-04 17:25（Asia/Shanghai）

# audit_results.py：实验完成后的只读审计

输入为run_v1、run_v2及偏好干预记录。程序核对75题全部完成、在线调用只来自本地Qwen、原生思考确实关闭、数据和运行代码哈希一致、每份JSON有中文说明、本轮服务端口已关闭，扫描输出是否包含现有DeepSeek密钥。按实际单题耗时计算最近秩P50/P95，并保留v2运行源码快照。结果输出outputs/audit_v2/facts.json及同名中文说明，不调用模型、不修改原始得分。

v1的category_correct只记录到流水线返回的类别，后续异常会漏计；本脚本将该字段标为reported_category_correct，主报告只使用v2独立保存的分类结果，不拿两轮分类字段直接做提升对比。
