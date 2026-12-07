最后修改：2026-11-30 17:53（Asia/Shanghai）

# evaluate：中文说明

读取冻结验证或测试题，真实调用原始或训练后模型，保存完整输入、原始回答与独立评分。六组：base_full、base_compressed、trained_full、trained_compressed、trained_masked、trained_swapped。所有组使用同一问题、同一JSON格式、贪心解码。交换规格组额外比较交换后应有的答案，判断模型是否跟随规格。单请求延迟单独预热后测量，不能用批量耗时除以批量大小冒充单请求延迟。输出保存在outputs/test_v1，所有JSON附同名说明。命令：python micu_token_demo/evaluate.py --latency；验证时指定--split validation、--groups和独立--output。

生成显式关闭use_model_defaults继承，并通过generate的do_sample=False参数锁定贪心；每条generation保存resolved_do_sample。旧validation_sampling_preflight因默认采样覆盖而作废，不计入正式结果。这个修正在训练结束后进行，未改动模型、数据或训练代码。
