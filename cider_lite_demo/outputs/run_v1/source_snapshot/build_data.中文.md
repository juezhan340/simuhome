最后修改：2026-12-04 17:08（Asia/Shanghai）

# build_data.py：输入、输出和功能

先保存15设备家庭、25题人工蓝图与隐藏预期，再调用DeepSeek完成设备关系发现、受限规则格式化、规则审阅、题面改写及语义审阅。输出data下冻结材料和outputs/construction_v1原始调用；拒绝改写项沿用原句。高层目标可行解的评分审阅在首次在线前另存evaluation_tasks，不覆盖原蓝图。
