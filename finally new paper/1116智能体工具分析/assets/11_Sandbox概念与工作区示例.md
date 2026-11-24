# Sandbox 概念与工作区示例图说明

该图用两组对照纠正“Sandbox 就等于自动回滚”的理解。左侧是临时副本或事务型沙箱：Agent 在副本、快照或 copy-on-write 工作区里修改，最后可以提交差异或丢弃整份副本。右侧是权限围栏或进程隔离型沙箱，也是 DSH 当前的定位：Session cwd 指向宿主上的真实目录，例如 `D:\project`；其中 `config.json` 的修改会直接落盘，`D:\other\config.json` 或 `C:\Windows` 等越界写入会被路径围栏或操作系统 runner 阻止。每个 Session 有一个固定 cwd，不同 Session 可以指向同一个真实目录，所以“真实 Session 工作区”表示这个 Session 的实际执行根，并没有承诺它在全机器唯一。

图下半部先给出判断一个沙箱时必须追问的四个问题，再增加一个专门的真实工作区实例长框。该实例假设两个 Session 都把 cwd 指向 `D:\project`：它们限制的是项目内与项目外的文件写入，隔离由文件路径检查和进程 runner 分别完成，项目内的真实修改会持久保留，Sandbox 本身不负责恢复，恢复要依靠 Git、备份、快照或一次性工作区副本。
