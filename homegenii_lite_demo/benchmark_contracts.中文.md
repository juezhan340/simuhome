# benchmark_contracts

最后修改：2026-11-28 18:33（Asia/Shanghai）

职责：预定义十类任务结构，每类五个参考规格及五个测试规格；参考和测试采用不同家庭ID、阈值、时间或设备组合。DeepSeek据此实际编写参考源码与中文问题。

输入：family、index、split。输出：contract、29实体模拟家庭、完整行为要求及4—7个反事实场景。oracle按规格独立计算带时刻的期望动作和全部状态；不读取参考代码、不调用候选Engine。grade让候选在现有受限解释器执行，逐步比较，任一场景失败即整题错。通知措辞可不同但不能为空；同刻独立动作不强制顺序，重复次数仍检查。

读取：fixtures与runtime。写入：无；只返回数据。范围：全部是独立模拟场景，不连接HA或真实设备。

notification说明只属于明确要求提醒的duration/cooldown/sequence规格，其他规格不引入隐含通知。
