"""中文：启动原版条件监控服务；spawn子进程导入本文件时先获得相同存储适配。"""
from runtime import bootstrap

# 中文：这行必须位于main守卫外，让Windows派生的轮询子进程也能读取同一SQLite状态。
bootstrap(worker=True)


def main():
    """中文：保持原版条件代码执行、10秒轮询与边沿触发，仅修正清空后旧进程残留。"""
    from sage.utils.trigger_server import ConditionTriggerServer, run_server
    original = ConditionTriggerServer._reset

    async def reset(self, request):
        """中文：清空测试条件后重启空轮询进程，避免上一题条件跨题残留。"""
        response = await original(self,request)
        self.run_process()
        return response

    ConditionTriggerServer._reset = reset
    run_server()


if __name__ == '__main__':
    main()
