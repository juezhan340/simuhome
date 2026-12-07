最后修改：2026-12-04 16:38（Asia/Shanghai）

# draw_walkthrough.py：同一道冰箱开门题的简版实现图

输入为正式frige_door_light轨迹已经核对的事实和初始化适配关系。输出到1129目录assets的三组新版本SVG及同名_preview.png：宿主初始化、餐厅灯CLIP定位、后台条件通知。三图均采用输入、单模块、输出的横向结构，字号36；处理细节在第4文档正文解释，不在图中塞入完整执行流程。

图中①—⑥及③a沿用源码架构编号。餐厅灯短ID c4b4…afc6对应正文完整设备ID，表示选中设备，不表示已控制设备。初始化图概括宿主适配；正式程序的具体调用顺序仍以run_validation.py和runtime.py为准。

运行：`python sageproject/deepseek_demo/draw_walkthrough.py`。每次生成新文件名，保留旧图与已冻结实验输出；渲染后查看PNG，再同步文档引用与修改时间。
