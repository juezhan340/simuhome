最后修改：2026-12-04 15:36（Asia/Shanghai）

# prepare_models：原模型文件准备

固定读取官方CLIP与MiniLM仓库元数据，流式下载本轮所需的权重、tokenizer与配置。大权重逐一核对官方LFS SHA256，再允许后续使用；全部记录版本与文件哈希。解决旧Hub客户端下载停滞问题，不改变原模型架构或权重。输出cache模型文件与preflight_v1/model_provenance.json及说明。
