最后修改：2026-11-30 17:53（Asia/Shanghai）

# demo：单题命令行演示

读取正式检查点、冻结设备规格与一题双阅读灯场景，真实比较完整输入和压缩输入的答案；--mode swapped可交换两个规格token。默认选择目标最大亮度为10的例题。--case可指定题号，--command可替换需求；自定义需求不复用原题标准答案。输出为原始输入、模型回答、分词长度和默认例题评分的JSON及同名说明。

```powershell
& 'D:/D_program/venvs/minimind/Scripts/python.exe' micu_token_demo/demo.py
& 'D:/D_program/venvs/minimind/Scripts/python.exe' micu_token_demo/demo.py --mode swapped
```

这是正式训练后的附加推理入口，不参与数据合成、训练或检查点选择。首次演示包含模型预热，不用它的耗时计算性能收益。
