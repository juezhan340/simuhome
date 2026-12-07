最后修改：2026-12-04 15:36（Asia/Shanghai）

# audit_report.py：正式运行后的只读审计

输入为run_v1的冻结计划、14题结果和所有真实调用。只有14题全部结束才能运行。程序重新核对原始源码与题目文件哈希，统计逐题调用、照片消歧、用户记忆召回，检查输出是否包含本机DeepSeek密钥及JSON是否附中文说明。最后将失败轨迹交给DeepSeek进行一次事后分析，保存在analysis_v1；分析不回传作答Agent，不修改得分。运行命令与run_validation.py相同解释器，入口改为audit_report.py。
