最后修改：2026-12-08 00:24（Asia/Shanghai）

# 4 SAGE整体例子调用图生成说明

代码`4_生成SAGE整体例子调用图.py`读取正式`run_v1/raw_calls`中本例的记录，核对实际Action入口和模型名，以及第一次、第二次顶层请求数量，再绘制第4文档第3章开头的整体调用图。

图中3个Agent角色是①主Agent、③设备Agent、④条件Agent。实际调用的非Agent工具按入口去重共8种：用户偏好、API规划器、API文档、照片消歧、设备状态读取、Python试跑、条件注册、设备命令执行。共享的规划器和文档工具不重复计数，⑥后台程序另计。三个Agent角色和工具中的语言生成共用DeepSeek，偏好工具另用MiniLM检索，照片工具用CLIP。

双向连线表示主Agent调用工具或子Agent后，结果返回主Agent；a—d标明第一次请求的实际先后。橙色虚线表示条件命中后的通知，第二次请求才执行开灯。同一编号表示同一角色再次参与，不能把重复出现的设备Agent算成新增Agent。

输出为新版本SVG、同名PNG及中文说明。脚本只核对封存证据并绘图，不运行模型、设备或后台服务，不修改成绩。生成后检查PNG，再更新第3章开头引用和修改时间。

```powershell
python -X utf8 "finally new paper/1129 adahome复现/assets/4_生成SAGE整体例子调用图.py"
```
