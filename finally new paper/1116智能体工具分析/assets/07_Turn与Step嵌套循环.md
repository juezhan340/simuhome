# Turn 与 Step 嵌套循环图说明

该图展示两个层级的循环。外层是 Turn 循环，每次 Turn 认领一批输入并执行一次完整处理。内层是 Step 循环，每个 Step 完成上下文组装、模型交互、工具执行和结果写回，并判断是否继续。Step 循环结束后当前 Turn 才结束。存在 next-turn 时外层开启下一 Turn，否则 React Agent Loop 回到 idle。
