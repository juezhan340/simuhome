最后修改：2026-12-08 00:03（Asia/Shanghai）

# 4 SAGE模型交互图生成说明

代码`4_生成SAGE模型接入说明图.py`读取正式记录`raw_calls/call_00133.json`，核对本例真实选择的用户偏好工具，再生成第4文档2.2的交互循环SVG、同名PNG和配图说明。图中A由LangChain组装提示，经DeepSeekChat适配后发送给DeepSeek；B由模型返回工具名和参数；C由LangChain执行Python工具；D把真实结果作为Observation追加到历史，再回到A。Final Answer表示结束。

本图只突出框架与模型之间的往返，模型参数、长JSON和日志字段移出图。A—D与SAGE模块①—⑥分开编号。保留MiCU宽版字号与配色，用双向箭头和循环线表达调用关系。脚本只读封存证据，不调用新模型、不执行工具、不修改实验成绩。每次输出新版本名，检查PNG后同步正文引用与修改时间，旧图保留。

```powershell
python -X utf8 "finally new paper/1129 adahome复现/assets/4_生成SAGE模型接入说明图.py"
```
