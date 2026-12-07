# Qwen3.5-0.8B官方配置快照说明

最后修改：2026-11-26 14:58（Asia/Shanghai）

来源：[Qwen官方config.json](https://huggingface.co/Qwen/Qwen3.5-0.8B/raw/main/config.json)。本文件是配置快照，不包含模型权重；未据此声称已在本机加载或运行分类。

| 字段 | 已核对内容 |
|---|---|
| 文本主干 | 24层，18个linear_attention与6个full_attention，每4层一组 |
| hidden_size | 1024 |
| intermediate_size | 3584 |
| vocab_size | 248320 |
| 全注意力 | 8个Query头，2个KV头，head_dim为256 |
| 文本Embedding与LM head | tie_word_embeddings为true |
| 视觉分支 | 配置中存在，图中纯文字路线不使用 |
| 两类线性头 | 假设带偏置，1024×2＋2＝2050参数，是本文候选，不是原模型已有头 |

其余配置包括线性注意力的状态维度、卷积核宽度、位置编码与缓存设置，完整值保存在同名JSON。图示基于文本主干，未展开视觉编码器、MTP与全部门控细节。
