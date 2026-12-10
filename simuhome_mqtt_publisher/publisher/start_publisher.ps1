# 后台启动 SimuHome → MQTT 发布器
#
# 启动方式用 Win32_Process.Create（经 WMI），不用 Start-Process，原因是三个都实测踩过（2026-11-26）：
#   ① Start-Process -RedirectStandardOutput 会另建管道、由启动者一直泵数据，启动者永不返回，
#      一键脚本把汇总打完也退不出来；
#   ② 带重定向时它把整份环境复制进字典，遇到 NO_PROXY / no_proxy 这种大小写重名直接抛
#      "Item has already been added"，发布器根本起不来；
#   ③ 从外部会话（DSH / 管道包装）里启动的子进程，调用方命令一结束就会被连带清掉，
#      发布器活不过 10 秒。WMI 建的进程挂在 WmiPrvSE 下，不受调用方进程树影响。
# 日志仍落到 logs\ 两个文件，重定向交给 cmd 的 1> 2>。

$root = Split-Path -Parent $PSScriptRoot
$script = Join-Path $PSScriptRoot "publisher.py"
$logDir = Join-Path $root "logs"

$python = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $python) { $python = (Get-Command py -ErrorAction SilentlyContinue).Source }
if (-not $python) {
    Write-Error "找不到 python，请安装 Python 3.11+ 并加入 PATH"
    exit 1
}

New-Item -ItemType Directory -Force -Path $logDir | Out-Null

$running = Get-CimInstance Win32_Process |
    Where-Object { $_.CommandLine -like "*publisher.py*" } |
    Select-Object -First 1

if (-not $running) {
    $logOut = Join-Path $logDir "publisher.console.log"
    $logErr = Join-Path $logDir "publisher.console.err.log"
    $cmdline = 'cmd /c ""' + $python + '" "' + $script + '" 1> "' + $logOut + '" 2> "' + $logErr + '""'
    $created = Invoke-CimMethod -ClassName Win32_Process -MethodName Create `
        -Arguments @{ CommandLine = $cmdline; CurrentDirectory = $PSScriptRoot }
    if ($created.ReturnValue -ne 0) {
        Write-Error "调用 Win32_Process.Create 失败（ReturnValue=$($created.ReturnValue)）"
        exit 1
    }
    Start-Sleep -Seconds 5
}

$proc = Get-CimInstance Win32_Process |
    Where-Object { $_.CommandLine -like "*publisher.py*" } |
    Select-Object -First 1

if ($proc) {
    Write-Output "发布器运行中：PID $($proc.ProcessId)，日志 $logDir\publisher.console.err.log"
} else {
    Write-Error "发布器未启动，请查看 $logDir\publisher.console.err.log"
}