# `start_publisher.ps1` 说明

最后修改：2026-11-26 22:47（Asia/Shanghai）

## 功能

把 SimuHome → MQTT 发布器（`publisher.py`）在后台拉起来，已在跑就跳过。

```text
输入   python（PATH 里第一个 3.11+；找不到就试 py）
输出   一行结果：发布器 PID 与日志路径，或启动失败原因
读取   publisher\publisher.py、logs\ 目录
写入   logs\publisher.console.log、logs\publisher.console.err.log（每次启动覆盖）
不负责   不连 SimuHome、不建 broker，只启动进程；broker 由 broker\start_mosquitto.ps1 负责
对应   simuhome_mqtt_publisher\publisher\start_publisher.ps1
```

## 启动方式为什么是 WMI

这台机器上试过三种启动写法，前两种都失败，第三种才稳：

```text
Start-Process -RedirectStandardOutput/-Error
  启动者会替子进程泵管道数据，于是永不返回；一键脚本汇总打完也退不出来
  另外它把整份环境复制进字典，遇到 NO_PROXY / no_proxy 这种大小写重名直接崩：
  "Item has already been added"

Start-Process cmd /c "python ... 1> log 2> err"
  不再挂住，但从外部会话（DSH、管道包装）里启动的子进程会随调用方命令结束被清掉，
  发布器活不过十秒

Win32_Process.Create（经 WMI，cmd /c 带 1> 2>）
  进程挂在 WmiPrvSE 下，不受调用方进程树影响；日志照旧落文件，脚本立刻返回
```

## 验证

```text
进程   Get-CimInstance Win32_Process -Filter "Name='python.exe'" 里有 publisher.py
日志   logs\publisher.console.err.log 应出现
       "已连接 broker：Success" 与 "已发布 discovery：3 个房间传感器组 + 9 switch + 2 climate + 1 fan"
HA     simuhome 实体 25 个、unavailable 0；sensor.simuhome_virtual_time 持续推进
停掉   publisher\stop_publisher.ps1；停 8 秒后实体应变 unavailable（LWT 生效）
```

2026-11-26 22:45 实测：脚本返回耗时约 6 秒，发布器 PID 19972 在后续独立命令里仍存活，25 个实体 0 unavailable，虚拟时间持续推进。

## 编码约定

本文件存成**带 BOM 的 UTF-8**。PowerShell 5.1 读无 BOM 的 `.ps1` 按本地代码页解码，中文会解坏，实测直接语法报错。
