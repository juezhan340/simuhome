最后修改：2026-11-30 17:53（Asia/Shanghai）

# test_core：中文说明

执行六项契约检查：训练测试句式隔离、仅静态规格被压缩、提示不含隐藏答案、同类规格确实改变目标值、反事实答案必要性、当前状态不泄露规格范围。输入data中冻结数据，输出unittest真实检查结果，不调用模型或API。命令：python micu_token_demo/test_core.py。
