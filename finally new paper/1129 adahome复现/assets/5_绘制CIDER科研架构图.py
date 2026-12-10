"""中文：依据CIDER原文图2、第四节和算法1绘制中文科研架构图，保留旧图。"""

from datetime import datetime
from functools import lru_cache
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo
import re
import xml.etree.ElementTree as ET

import cairosvg
from PIL import ImageFont


ROOT = Path(__file__).resolve().parent
DOC = ROOT.parent / '5_CIDER_本地Qwen4B简版复现.md'
WIDTH, HEIGHT = 1800, 1030
INK, MUTED, LINE = '#203047', '#607187', '#7a8b9e'
GREEN, PURPLE, ORANGE = '#347f76', '#7760a6', '#ad7533'


@lru_cache(maxsize=64)
def font(size, bold=False):
    """中文：使用真实中文字体测量文字，检查模块内文字是否超宽。"""
    name = 'msyhbd.ttc' if bold else 'msyh.ttc'
    return ImageFont.truetype(str(Path('C:/Windows/Fonts') / name), size)


def text(parts, x, y, value, size=22, bold=False, color=INK, anchor='start', limit=None):
    """中文：绘制可编辑的SVG文本，并检查其实际宽度与画布边界。"""
    width = font(size, bold).getlength(value)
    left = x - width / 2 if anchor == 'middle' else x
    assert 0 <= left and left + width <= WIDTH, (value, left, width)
    assert limit is None or width <= limit, (value, width, limit)
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                 f'text-anchor="{anchor}" fill="{color}">{escape(value)}</text>')


def rect(parts, x, y, w, h, fill='white', stroke='#c5cfda', radius=7, dashed=False):
    """中文：以细边框与浅色背景组织阶段，避免阴影和装饰性大卡片。"""
    dash = ' stroke-dasharray="7 5"' if dashed else ''
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash}/>')


def arrow(parts, path, kind='flow', dashed=False, head=True):
    """中文：区分主流程、图谱知识支持、状态反馈和必要的计划修订。"""
    color = {'flow': LINE, 'knowledge': GREEN, 'revision': ORANGE}[kind]
    dash = ' stroke-dasharray="7 5"' if dashed else ''
    marker = f' marker-end="url(#{kind})"' if head else ''
    parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.5" '
                 f'stroke-linejoin="round"{dash}{marker}/>')


def badge(parts, x, y, w, value, color=PURPLE, fill='#f1ecf8', size=19):
    """中文：用窄标签标记模型职责，与外围程序模块明确区分。"""
    rect(parts, x, y, w, 34, fill, color, radius=5)
    text(parts, x + w / 2, y + 24, value, size, True, color, 'middle', w - 14)


def document_icon(parts, x, y, color):
    """中文：用重叠文档轮廓表示计划集合，不暗示固定候选数量。"""
    for dx, dy in [(5, -5), (0, 0)]:
        rect(parts, x + dx, y + dy, 29, 35, 'white', color, radius=2)
    for dy in [11, 18, 25]:
        parts.append(f'<path d="M{x+6} {y+dy}H{x+22}" stroke="{color}" stroke-width="1.6"/>')


def knowledge_graph(parts, x, y):
    """中文：用关系网络表现设备、房间、状态、用户与规则的统一图谱。"""
    nodes = [(-145, 0, '设备'), (-145, 65, '房间'), (0, -5, '状态'),
             (0, 67, '用户'), (145, 0, '偏好'), (145, 65, '规则')]
    for a, b in [(0, 1), (0, 2), (0, 3), (1, 3), (2, 5), (3, 4), (3, 5), (4, 5)]:
        ax, ay, _ = nodes[a]
        bx, by, _ = nodes[b]
        parts.append(f'<path d="M{x+ax} {y+ay}L{x+bx} {y+by}" stroke="#a7c7bf" stroke-width="2"/>')
    for dx, dy, value in nodes:
        rect(parts, x + dx - 37, y + dy - 20, 74, 40, '#f1f8f5', '#a0c4b8', 5)
        text(parts, x + dx, y + dy + 7, value, 20, False, GREEN, 'middle')


def build():
    """中文：组成离线和在线两条横向流程，并检查全部标签的宽度。"""
    p = []
    text(p, 32, 48, 'CIDER：本体知识增强的端侧意图推理', 36, True)
    text(p, 34, 79, '离线构建家庭知识，在线按指令类型检索、规划与选择', 21, color=MUTED)
    badge(p, 1285, 24, 115, '知识图谱', GREEN, '#edf7f2', 18)
    badge(p, 1420, 24, 145, '端侧小模型', PURPLE, '#f1ecf8', 18)
    badge(p, 1585, 24, 180, '离线云模型', ORANGE, '#fcf3e5', 18)

    # 中文：背景划分为离线知识构建与在线推理两大阶段。
    rect(p, 28, 100, 1744, 322, '#fbfcfd', '#bcc9d7', 9)
    text(p, 50, 140, 'A  离线知识构建', 28, True)
    text(p, 360, 139, '家庭事实 + 用户经验 + 常识关联', 21, color=MUTED)
    rect(p, 28, 480, 1744, 510, '#fcfcfe', '#bcc9d7', 9)
    text(p, 50, 521, 'B  在线端侧推理', 28, True)
    badge(p, 380, 494, 315, '端侧模型：Gemma-3-12B', size=20)

    # 中文：先画跨模块连接线，避免其覆盖模块内部标签。
    arrow(p, 'M325 286H380')
    arrow(p, 'M1190 286H1245')
    arrow(p, 'M1410 398V552H406', 'knowledge', True, False)
    for x in [406, 704, 1357]:
        arrow(p, f'M{x} 552V576', 'knowledge', True)
    text(p, 910, 540, '图谱知识支持：意图消解 / 子图检索 / 计划校验', 20, color=GREEN)
    for x1, x2 in [(232, 262), (546, 578), (826, 866), (1182, 1218), (1492, 1526)]:
        arrow(p, f'M{x1} 720H{x2}')
    arrow(p, 'M1357 873V923H1026V875', 'revision', True)
    text(p, 1080, 913, '必要时修订计划', 20, color=ORANGE)
    arrow(p, 'M1637 873V951H1755V449H1604V399', 'knowledge')
    text(p, 1536, 979, '状态变更 → 图谱增量维护', 18, color=GREEN, anchor='middle', limit=370)

    # 中文：家庭资料作为共同来源，不将隐藏评分标准混入论文架构。
    rect(p, 55, 167, 270, 231)
    text(p, 76, 204, '① 家庭资料', 27, True)
    for yy, top, sub in [(237, '房间与设备', '布局 / 能力 / 当前状态'),
                         (291, '用户经验', '偏好 / 习惯 / 交互记录'),
                         (345, '已有自动化', '触发条件 / 动作配置')]:
        p.append(f'<circle cx="80" cy="{yy-6}" r="4" fill="#90a6b8"/>')
        text(p, 94, yy, top, 22, True)
        text(p, 94, yy + 24, sub, 18, color=MUTED, limit=220)

    # 中文：本体构建的三个内部阶段对应原文的基础、个性化及常识扩展。
    rect(p, 385, 167, 805, 231)
    text(p, 405, 204, '② 本体与规则构建', 27, True)
    inner = [(405, 225, '基础本体', ['环境信息解析', '本体实体与关系']),
             (665, 225, '个性化知识', ['经验与偏好分析', '用户规则集成'])]
    for x, w, title, lines in inner:
        rect(p, x, 236, w, 135, '#f5f8fb', '#c3cfdb', 5)
        text(p, x + w / 2, 269, title, 24, True, anchor='middle')
        for j, value in enumerate(lines):
            text(p, x + w / 2, 307 + j * 30, value, 21, color=MUTED, anchor='middle')
    rect(p, 925, 236, 245, 135, '#fffaf1', '#dfc69e', 5)
    badge(p, 939, 249, 217, 'Gemini 2.5 Flash', ORANGE, '#fcf3e5', 19)
    text(p, 1047, 315, '发现设备常识关联', 21, anchor='middle')
    text(p, 1047, 346, '格式化协同 / 冲突规则', 20, color=MUTED, anchor='middle')
    arrow(p, 'M630 304H660')
    arrow(p, 'M890 304H920')

    # 中文：图谱共享给多个在线阶段，模型参数本身不作为家庭知识存储。
    rect(p, 1250, 167, 494, 231, '#f6fbf8', '#a7c5b9')
    text(p, 1272, 204, '③ 本体知识图谱', 27, True, GREEN)
    knowledge_graph(p, 1498, 263)
    text(p, 1498, 377, '家庭事实 + 个性化知识 + 关联规则', 21, color=GREEN, anchor='middle')

    # 中文：意图解析保留模型模板填充与程序分类的职责区别。
    rect(p, 52, 669, 180, 102, '#f2f5fa', '#bac7d7', 6)
    text(p, 142, 710, '用户需求', 25, True, anchor='middle')
    text(p, 142, 745, '+ 现场上下文', 20, color=MUTED, anchor='middle')
    rect(p, 266, 578, 280, 295)
    text(p, 286, 617, '④ 意图解析', 27, True)
    badge(p, 285, 639, 242, 'sLLM：语义模板填充', size=21)
    text(p, 406, 710, '程序映射五类指令', 21, True, anchor='middle')
    for yy, value in [(747, 'a 目标明确   b 动作明确'),
                      (778, 'c 目标驱动   d 上下文依赖'),
                      (809, 'e 状态查询')]:
        text(p, 406, yy, value, 18, color=MUTED, anchor='middle', limit=250)
    text(p, 406, 851, '结合上下文消解目标与意图', 19, anchor='middle', limit=250)

    # 中文：用小型子图突出按意图检索，而非给模型整份家庭图谱。
    rect(p, 582, 578, 244, 295)
    text(p, 602, 617, '⑤ 相关子图检索', 25, True)
    for ax, ay, bx, by in [(664, 681, 707, 658), (707, 658, 750, 688),
                           (664, 681, 692, 724), (692, 724, 750, 688)]:
        p.append(f'<path d="M{ax} {ay}L{bx} {by}" stroke="#a7c7bf" stroke-width="2"/>')
    for x, y, radius, color in [(664, 681, 10, '#c0ddd0'), (707, 658, 13, GREEN),
                               (750, 688, 10, '#c0ddd0'), (692, 724, 10, '#c0ddd0')]:
        p.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}" stroke="white" stroke-width="2"/>')
    text(p, 704, 771, '意图选种子 → k跳遍历', 20, anchor='middle', limit=225)
    text(p, 704, 815, '设备 / 状态 / 偏好', 21, color=GREEN, anchor='middle')
    text(p, 704, 846, '协同与冲突规则', 21, color=GREEN, anchor='middle')

    # 中文：计划集合分支保留原文类别，不规定每组固定生成几份计划。
    rect(p, 870, 578, 312, 295)
    text(p, 891, 617, '⑥ 计划生成', 27, True)
    badge(p, 1083, 591, 78, 'sLLM', size=18)
    text(p, 1026, 654, '按指令类别组织计划集合', 21, color=MUTED, anchor='middle')
    for yy, label, sub, color, fill in [(679, 'a / e  必需计划集', '明确目标 / 状态查询', GREEN, '#f0f8f3'),
                                      (776, 'b / c / d  候选计划集', '动作 / 目标 / 上下文驱动', PURPLE, '#f4f0fa')]:
        rect(p, 892, yy, 268, 76, fill, color, 5)
        document_icon(p, 908, yy + 23, color)
        text(p, 954, yy + 31, label, 20, True, color, limit=202)
        text(p, 954, yy + 58, sub, 17, color=MUTED, limit=202)

    # 中文：先由规则检查，再让端侧模型评价有效计划，二者不混画。
    rect(p, 1222, 578, 270, 295)
    text(p, 1242, 617, '⑦ 计划选择', 27, True)
    rect(p, 1240, 640, 234, 72, '#f3f6fa', '#bccada', 5)
    text(p, 1357, 670, '冲突检查', 23, True, anchor='middle')
    text(p, 1357, 699, '过滤非法 / 冲突计划', 19, color=MUTED, anchor='middle')
    arrow(p, 'M1357 712V735')
    rect(p, 1240, 740, 234, 102, '#f3eef9', '#b8a9cf', 5)
    text(p, 1357, 777, 'sLLM评分与选优', 22, True, PURPLE, 'middle')
    text(p, 1357, 813, '输出可执行计划', 21, anchor='middle')

    # 中文：执行后返回用户，并通过设备事件维护后续推理使用的知识图谱。
    rect(p, 1530, 578, 214, 295)
    text(p, 1637, 617, '⑧ 执行与响应', 25, True, anchor='middle')
    for yy, value in [(684, '设备API调用'), (757, '设备状态回读'), (830, '返回用户结果')]:
        text(p, 1637, yy, value, 22, anchor='middle')
    arrow(p, 'M1637 698V725')
    arrow(p, 'M1637 771V798')

    text(p, 34, 1020, '实线：处理与状态流；绿色虚线：知识支持；橙色虚线：计划修订。云模型只参与离线构建，在线不逐次请求云端。', 19, color=MUTED)
    return '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
        '<title>CIDER中文科研架构：离线知识构建与在线端侧推理</title>',
        '<desc>依据原文图2、第四节和算法1，展示家庭资料、本体构建、知识图谱与在线解析、检索、计划生成、选择及执行。编号与复现文档一致。</desc>',
        '<defs>',
        *[f'<marker id="{name}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="{color}"/></marker>'
          for name, color in [('flow', LINE), ('knowledge', GREEN), ('revision', ORANGE)]],
        '</defs>', '<rect width="1800" height="1030" fill="white"/>',
        '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">', *p, '</g></svg>',
    ])


def main():
    """中文：保存带时间的新SVG和PNG，插入原图之前，并更新主文档修改时间。"""
    now = datetime.now(ZoneInfo('Asia/Shanghai'))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    stem = f'5_CIDER_中文科研架构_v1_{now:%Y%m%d_%H%M%S}'
    svg, png = ROOT / (stem + '.svg'), ROOT / (stem + '_preview.png')
    source = build()
    ET.fromstring(source)
    svg.write_text(source, encoding='utf-8')
    cairosvg.svg2png(bytestring=source.encode('utf-8'), write_to=str(png))
    block = ('<!-- figure:5_research_arch -->\n'
             '下图概览原论文的核心流程，①—⑧沿用本文编号。模型名称对应原论文，后文说明本地替换；修订箭头表示原文案例中的能力，不预设固定重试次数。\n\n'
             f'![CIDER中文科研架构：离线知识构建与在线端侧推理](assets/{png.name})\n\n'
             f'[打开可编辑SVG](assets/{svg.name})\n'
             '<!-- /figure:5_research_arch -->\n\n')
    doc = DOC.read_text(encoding='utf-8-sig')
    pattern = r'<!-- figure:5_research_arch -->[\s\S]*?<!-- /figure:5_research_arch -->\n*'
    if re.search(pattern, doc):
        doc = re.sub(pattern, lambda _: block, doc, count=1)
    else:
        assert '<!-- figure:5_arch -->' in doc
        doc = doc.replace('<!-- figure:5_arch -->', block + '<!-- figure:5_arch -->', 1)
    doc = re.sub(r'^最后修改：[^\n]*', f'最后修改：{stamp}（Asia/Shanghai）', doc, count=1)
    DOC.write_text(doc, encoding='utf-8')
    note = (f'最后修改：{stamp}（Asia/Shanghai）\n\n# 5 CIDER中文科研架构图\n\n'
            '依据本地CIDER原文图2、§IV及算法1重绘。①—⑧对应主文档原有编号；'
            '顶部为离线图谱构建，底部为在线端侧推理。模型名称为论文使用的Gemini 2.5 Flash与Gemma-3-12B。'
            '绿色虚线表示共享知识支持，状态反馈表示原文图谱维护；橙色修订线不代表demo已实现固定重试机制。'
            '候选计划没有固定数量。本图不添加独立评分材料，不修改既有实验结果。\n\n'
            f'![预览]({png.name})\n\n[SVG]({svg.name})\n')
    (ROOT / (stem + '.中文.md')).write_text(note, encoding='utf-8')
    print(f'SVG={svg}\nPNG={png}\nDOC={DOC}')


if __name__ == '__main__':
    main()
