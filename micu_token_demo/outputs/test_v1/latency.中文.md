最后修改：2026-11-30 17:53（Asia/Shanghai）

# latency：数据说明


本机单请求、同模型、交替输入、预热后测量；prefill为GPU同步的模型前向时间，generation含prefill和自回归生成，不含加载、tokenize或设备物理执行。

[完整JSON](latency.json)

完整字段和长文本保存在同名JSON；此处不重复展开整批原始轨迹。
