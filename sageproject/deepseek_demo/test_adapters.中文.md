最后修改：2026-12-04 15:36（Asia/Shanghai）

# test_adapters：基础设施契约检查

输入为独立命名的SQLite数据库及手工最小布尔条件。验证upsert不会重复写入、真实子进程读到更新，以及原版check_conditions首次true触发、持续true不重复、false后true重新触发。输出contract_checks.json及同名说明。它不调用大模型，不能代替14题模型评测。
