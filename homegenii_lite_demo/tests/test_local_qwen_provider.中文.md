# tests/test_local_qwen_provider

最后修改：2026-11-28 19:37（Asia/Shanghai）

测试本地客户端拒绝带思考内容的响应，并在无效JSON时保留完整原始输出及释放并发计数。测试HTTP响应通过mock提供，不加载模型或调用任何API。
