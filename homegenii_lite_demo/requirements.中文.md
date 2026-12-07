# Python依赖

最后修改：2026-11-27 22:57（Asia/Shanghai）

requirements.txt列出numpy、scikit-learn、requests与pytest。前两者用于轻量聚类检索，requests用于模型API及可选HA验证，pytest仅用于验证。界面使用标准库HTTP服务，不依赖前端打包。当前环境已安装这些依赖。

websocket-client>=1.6：订阅HA原生事件，独立确认自动化已经调用脚本并返回结果。
