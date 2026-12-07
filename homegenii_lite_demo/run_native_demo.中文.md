最后修改：2026-11-27 22:59（Asia/Shanghai）

输入：--output新目录；--inject-error可选。默认生成后停止，可查看candidate.json；--resume --approve批准并部署已生成候选。首次批准部署自动检查并补齐官方python_script集成，随后安装自动化和脚本、发原生事件验收、双端回读、停用专用规则并恢复设备。无浏览器依赖，无fixture回退。

补充真实时钟验收：四轮事件后，临时将同一条自动化的time设为约12秒后，等待HA自行调度；验收完成恢复23点配置、关闭演示规则并逐台恢复设备。保存clock_verification.json及同名中文说明。该轮不发送触发事件，也不直接调用脚本。
