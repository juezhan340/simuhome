最后修改：2026-12-09 22:56（Asia/Shanghai）

# download_data.py：公开数据下载与校验

输入为代码固定的Hugging Face数据集提交版本；输出为data_raw两份原始JSONL、同名说明与data/source.json。下载采用临时文件写完后改名，记录SHA-256、大小、行数。打印去重后的单动作分布，供后续确定简版任务覆盖范围。此步骤没有调用本地模型，也未合成或修改标准答案。
