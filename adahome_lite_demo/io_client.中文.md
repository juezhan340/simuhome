# 1：模型调用与证据保存

最后修改：2026-11-29 22:02（Asia/Shanghai）

输入为调用标签、system、user、JSON或草稿输出模式和可选约束错误。输出为真实文本、实际耗时与token。DeepSeek凭据从现有项目配置读取，原始记录不包含密钥。Qwen关闭原生thinking并使用greedy生成；Draft文本与Action在普通content中。

每次真实调用落盘raw_calls同名JSON及中文说明。相同标签续跑前核对请求完全相同，只重用实际存在的响应。HTTP错误单独保留，最多一次网络重试；不将网络异常当作语义纠错。JSON对象模式会检查提示显式包含JSON一词，满足本地DeepSeek兼容服务的协议要求。save为每份JSON创建中文说明，小数据完整展开，大轨迹给出完整文件入口。
