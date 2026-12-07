"""中文：将12文档两道题的已有证据排成SVG对比图，并导出高清PNG。"""
from pathlib import Path
from html import escape
import cairosvg

ROOT = Path(__file__).resolve().parent
STAMP = "2026-11-29 20:31"


def build(qid, subtitle, inputs, old_lines, thought, new_lines, expected, old_actual, new_actual, old_score, new_score, lesson):
    """中文：按共同输入、模型输出、静态检查、场景预期、实际执行和评分顺序排版。"""
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1250" viewBox="0 0 1200 1250"><title>{escape(qid + subtitle)}</title>',
             '<style>text{font-family:"Microsoft YaHei",sans-serif;fill:#20334a} .small{font-size:18px} .body{font-size:21px} .label{font-size:22px;font-weight:700} .code{font-family:Consolas,"Microsoft YaHei",monospace;font-size:21px}</style>',
             '<rect width="1200" height="1250" fill="#f5f7fb"/>']

    def box(x, y, w, h, fill, stroke="#d7e0eb"):
        # 中文：统一卡片圆角与边框，保持左右两组对齐。
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}"/>')

    def text(x, y, value, css="body", color=None):
        # 中文：转义原始输出中的比较符和引号，避免破坏SVG结构。
        style = f' style="fill:{color}"' if color else ""
        parts.append(f'<text x="{x}" y="{y}" class="{css}"{style}>{escape(value)}</text>')

    def lines(x, y, values, css="body", gap=31):
        # 中文：按人工核对的行宽排文字，防止中文被自动换行截断。
        for i, value in enumerate(values):
            text(x, y + gap * i, value, css)

    def arrow(x, y1, y2):
        # 中文：箭头仅表示宿主的数据处理顺序，不表示模型自主调用工具。
        parts.append(f'<path d="M{x} {y1}V{y2 - 7}" stroke="#8296ad" stroke-width="2"/><path d="M{x-5} {y2-11}L{x} {y2-5}L{x+5} {y2-11}" fill="none" stroke="#8296ad" stroke-width="2"/>')

    text(32, 43, f"{qid}  |  {subtitle}", "label")
    text(32, 76, "同一道题、同样的首轮提示与检索结果；对比两轮实验的首次生成", "small")

    box(32, 98, 1136, 143, "#eaf0fa")
    text(52, 130, "M02—M05  共同输入：题目要求与压缩参考", "label")
    lines(52, 163, inputs, gap=30)
    arrow(315, 242, 264)
    arrow(885, 242, 264)

    box(32, 265, 552, 258, "#fff3ef", "#edb7a7")
    box(616, 265, 552, 258, "#edf8f3", "#a9d8c1")
    text(52, 300, "M06  关闭思考：原始字段节选与解读", "label", "#9c452e")
    lines(52, 343, old_lines[:2], "code", 34)
    text(52, 432, "解读：" + old_lines[2], "body")
    text(636, 300, "M06  开启思考：核对需求后输出", "label", "#20664e")
    text(636, 335, "思考原文节选：", "small")
    lines(636, 365, thought, "small", 27)
    text(636, 432, "最终输出节选：", "small")
    lines(636, 465, new_lines, "code", 32)
    text(52, 493, "差异解读见下方执行与评测。", "small")

    arrow(315, 524, 548)
    arrow(885, 524, 548)
    box(32, 549, 1136, 68, "#ffffff")
    text(52, 577, "M07  两份规则均通过程序化格式与接口检查；各只生成一次，没有纠错。", "body")
    text(52, 603, "合法的时间或阈值仍可能不符合用户需求，需要继续执行评测。", "small")
    arrow(600, 618, 641)

    box(32, 642, 1136, 139, "#edf0ff", "#b9c4ee")
    text(52, 674, "M08  测试输入 → 各测试时刻的预期设备状态与动作", "label")
    lines(52, 707, expected, gap=29)
    arrow(315, 782, 806)
    arrow(885, 782, 806)

    box(32, 807, 552, 176, "#fff3ef", "#edb7a7")
    box(616, 807, 552, 176, "#edf8f3", "#a9d8c1")
    text(52, 840, "M09  关闭思考的模拟后端执行结果", "label", "#9c452e")
    text(636, 840, "M09  开启思考的模拟后端执行结果", "label", "#20664e")
    lines(52, 876, old_actual, gap=29)
    lines(636, 876, new_actual, gap=29)
    arrow(600, 984, 1006)

    box(32, 1007, 1136, 140, "#ffffff")
    text(52, 1038, "M10—M11  同一场景、同一测试时刻：预期与实际比较，再汇总整题", "label")
    text(52, 1076, old_score, "body", "#9c452e")
    text(636, 1076, new_score, "body", "#20664e")
    text(52, 1116, lesson, "body")
    text(32, 1181, "执行结果来自自写模拟后端；各场景重置家庭、规则记忆与虚拟时间引擎。", "small")
    text(32, 1210, "比较范围：设备状态＋服务动作时刻、次数和目标；执行失败不反馈给模型修正。", "small")
    text(32, 1238, "历史两轮的采样与输出预算也有变化；本图展示观察到的改正，不单独证明思考开关的因果作用。", "small")
    parts.append('</svg>')
    stem = f"12_{qid}思考开关对比_v1_20261129_2030"
    svg = ROOT / (stem + ".svg")
    svg.write_text("\n".join(parts), encoding="utf-8")
    cairosvg.svg2png(url=str(svg), write_to=str(ROOT / (stem + "_preview.png")), scale=2)
    (ROOT / (stem + ".中文.md")).write_text(
        f"# 12：{qid}思考开关对比图说明\n\n最后修改：{STAMP}（Asia/Shanghai）\n\n"
        f"本图对应12文档的{qid}案例，按M02—M11展示共同输入、原始输出节选、场景预期、模拟后端执行结果及原评测成绩。"
        "M编号沿用11文档；省略的原始字段可从12文档链接的完整回答回查。思考节选保持原文，换行仅服务排版。\n\n"
        f"SVG源文件：`{stem}.svg`。主文档嵌入两倍分辨率的`{stem}_preview.png`。\n\n"
        "输入证据为既有开关思考两轮的answers与raw_calls；图不产生新模型调用，也不更改题目、评分或原始结果。\n", encoding="utf-8")
    print(svg.name)


def main():
    """中文：分别绘制阈值适配和定时温差适配两个案例，不改变原实验记录。"""
    build("Q001", "阈值60 → 75：为什么这次会触发？",
          ["用户需求指令：PM10新进入严格大于75区间，净化器off才开启；初始超标不触发。",
           "检索参考：R001阈值60；R018按模式与PM10分支。宿主检索、压缩后放入相同提示。",
           "可见家庭：test1，PM10=25、净化器off；下方隐藏测试输入不提供给模型。"],
          ['"kind": "numeric_state"', '"above": 60', "净化器off时调用turn_on"],
          ["应该使用75作为阈值，而参考中的条件是60，", "这可能需要修正。"],
          ['"kind": "numeric_state"', '"above": 75'],
          ["正常跨越场景：初始PM10=73、净化器off；t=1时PM10变为76，t为虚拟秒。",
           "预期：t=1净化器on，调用一次turn_on；其他设备不动、没有额外通知。",
           "同一份规则分别接受六个场景测试；题目预期不随模型输出改变。"],
          ["73已经大于60，73→76没有新跨越。", "t=1：净化器off，没有turn_on。", "规则未触发，正常跨越场景失败。"],
          ["73→76跨越75，且净化器为off。", "t=1：净化器on，一次turn_on。", "与该时刻的预期状态及动作一致。"],
          "关闭思考：4/6场景通过，整题失败", "开启思考：6/6场景通过，整题通过",
          "关键改正：trigger阈值适配为75；额外的else/pass不改变执行行为。")
    build("Q044", "08:25 → 16:25，温差4 → 6",
          ["用户需求指令：每天16:25计算卧室减室外温度；温差严格大于6开风扇，否则关闭。",
           "检索参考：R044在08:25比较温差是否大于4；R043在10:20比较温度最小值。",
           "可见家庭：test1，卧室30、室外20、风扇off；传感器变化本身不触发。"],
          ['"kind": "time", "at": "08:25"', "if diff > 4:", "test1实体与减法已经适配正确"],
          ["用户的时间是16:25，所以trigger应该设置", "为time, at:16:25。"],
          ['"kind": "time", "at": "16:25"', "if diff > 6:"],
          ["温差大于6场景：初始卧室27、室外20（温差7），风扇off；按虚拟时间推进。",
           "预期：16:24:59风扇off、无调用；16:25:00风扇on、一次turn_on。",
           "边界场景另测温差恰好6：16:25应调用一次turn_off，风扇保持off。"],
          ["推进时间时，记录08:25提前开启。", "16:24:59：风扇on，已有一次turn_on。", "首个检查点失败，停止当前场景；", "没有继续执行到16:25。"],
          ["16:24:59：风扇off，无调用。", "16:25：风扇on，一次turn_on。", "温差恰好6的独立场景也通过：", "16:25调用turn_off，风扇off。"],
          "关闭思考：1/5场景通过，整题失败", "开启思考：5/5场景通过，整题通过",
          "关键改正：时间与阈值都适配；旧规则首先因提前执行而失败，不能只归因于阈值。")


if __name__ == "__main__":
    # 中文：直接运行时生成两张SVG、同名PNG预览及资源说明。
    main()
