最后修改：2026-12-05 21:35（Asia/Shanghai）

# build_data：中文说明

职责：程序先固定16段对话24轮输入的必要动作与状态，再请DeepSeek改写并用第二次请求审阅语义。输入：人工固定规格。输出：data/episodes.json、manifest.json和离线调用轨迹。12道独立任务与4段三轮对话覆盖直接控制、主动响应、澄清、偏好、自动化。冻结后禁止覆盖；拒绝改写回退原句并标记。运行：python harmony_lite_demo/build_data.py。
