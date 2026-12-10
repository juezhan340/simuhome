"""中文：绘制论文架构、真实例题和结果对照SVG，保留各版本及PNG预览。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import argparse
import math
import json
import re
import cairosvg
from PIL import ImageFont
from common import OUT, DATA, PROJECT, load, save, stamp

ASSETS = PROJECT / 'finally new paper/1129 adahome复现/assets'
W = 1800
INK, MUTED = '#21334a', '#617388'
COLORS = ['#4f86b5', '#498d7b', '#a77e47']


def font(size, bold=False):
    """中文：用实际中文字体测量宽度，避免长句超出模块边界。"""
    return ImageFont.truetype('C:/Windows/Fonts/' + ('msyhbd.ttc' if bold else 'msyh.ttc'), size)


def text(parts, x, y, value, size=23, bold=False, color=INK, limit=None):
    """中文：绘制纯矢量文字，检查边界，不嵌入截图。"""
    width = font(size, bold).getlength(value)
    assert x >= 0 and x + width <= W, (value, x, width)
    assert limit is None or width <= limit, (value, width, limit)
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(value)}</text>')


def rect(parts, x, y, width, height, fill='white', stroke='#bbc9d7', dashed=False):
    """中文：浅色分区配细边框，强调数据与模型关系。"""
    dash = ' stroke-dasharray="8 6"' if dashed else ''
    parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{dash}/>')


def arrow(parts, path, color='#6f8295'):
    """中文：用连续箭头表示实际先后顺序。"""
    parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.5" marker-end="url(#arrow)"/>')


def wrap(value, size, width):
    """中文：按字体实测宽度换行，保留完整字段内容。"""
    lines, line = [], ''
    units = re.findall(r'[A-Za-z0-9_./-]+[,;:!?]?|\n|[^\S\n]+|.', value)
    for unit in units:
        if unit == '\n':
            lines.append(line.rstrip())
            line = ''
        elif line and font(size).getlength(line + unit) > width:
            lines.append(line.rstrip())
            line = unit.lstrip()
        else:
            line += unit if line else unit.lstrip()
    if line:
        lines.append(line)
    assert all(font(size).getlength(x) <= width for x in lines), lines
    return lines


def box(parts, x, y, title, lines, fill='#f2f6fb', height=220, size=23):
    """中文：模块编号和名称在论文图、实例图及正文统一。"""
    rect(parts, x, y, 520, height, fill)
    text(parts, x + 22, y + 38, title, 26, True, limit=476)
    cy = y + 79
    for value in lines:
        for line in wrap(value, size, 476):
            text(parts, x + 22, cy, line, size, limit=476)
            cy += size + 10
    assert cy <= y + height + 4, (title, cy, y + height)


def canvas(title, height=920):
    """中文：创建统一论文风格画布和箭头定义。"""
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="{height}" viewBox="0 0 1800 {height}">',
             '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#6f8295"/></marker></defs>',
             '<rect width="1800" height="100%" fill="white"/>', '<g font-family="Microsoft YaHei,DejaVu Sans,sans-serif">']
    text(parts, 60, 59, title, 32, True)
    return parts


def save_svg(parts, stem, description, revision=1):
    """中文：每次生成新版本文件，输出同名PNG预览与中文说明。"""
    ASSETS.mkdir(parents=True, exist_ok=True)
    version = datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y%m%d_%H%M%S')
    path = ASSETS / (stem + f'_v{revision}_' + version + '.svg')
    assert not path.exists()
    path.write_text(''.join(parts) + '</g></svg>', encoding='utf-8')
    cairosvg.svg2png(url=str(path), write_to=str(path.with_name(path.stem + '_preview.png')), scale=1.2)
    path.with_suffix('.中文.md').write_text('最后修改：' + stamp() + '（Asia/Shanghai）\n\n# ' + stem + '\n\n' + description + '\n\n由ondevice_llm_lite_demo/render_figures.py生成，正文直接引用SVG。\n', encoding='utf-8')
    return path.name


def architecture_arrow(parts, path, kind='flow'):
    """中文：实线表示数据流，紫色虚线表示部署权重，绿色虚线表示训练监督。"""
    colors = {'flow': '#53667b', 'weights': '#7c6aa5', 'supervision': '#438573', 'profile': '#929dac'}
    dash = '' if kind == 'flow' else ' stroke-dasharray="6 5"'
    parts.append(f'<path d="{path}" fill="none" stroke="{colors[kind]}" stroke-width="2" '
                 f'stroke-linejoin="round" marker-end="url(#arch-{kind})"{dash}/>')


def matrix_icon(parts, x, y, color):
    """中文：小权重矩阵仅作结构示意，格子不表示真实数值或量化精度。"""
    for row in range(4):
        for col in range(6):
            opacity = .35 + .13 * ((row + 2 * col) % 5)
            parts.append(f'<rect x="{x+col*9}" y="{y+row*9}" width="7" height="7" rx="1" fill="{color}" opacity="{opacity}"/>')


def overview():
    """中文：从整篇论文视角呈现领域模型构建、本地双能力助手与实验验证。"""
    p = canvas('On-Device LLMs  /  论文整体框架', 1050)
    text(p, 60, 105, '研究目标：让资源受限的本地家庭助手，同时生成准确的控制命令与自然回复', 24, color=MUTED)
    for kind, color in [('flow', '#53667b'), ('weights', '#7c6aa5'), ('supervision', '#438573'), ('profile', '#929dac')]:
        p.append(f'<defs><marker id="arch-{kind}" markerWidth="9" markerHeight="9" refX="8" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="{color}"/></marker></defs>')
    # 中文：上层只保留全论文的模型构建主线，省略损失、参数和量化矩阵。
    rect(p, 55, 153, 1690, 227, '#f7f9fc', '#dae2eb')
    text(p, 78, 184, '①—③  构建领域模型', 20, True, '#6b7890')
    for dx, dy in [(12, -10), (6, -5), (0, 0)]:
        rect(p, 95+dx, 220+dy, 83, 102, '#ffffff', '#aebfd1')
    for yy, color in [(245, '#6388ab'), (267, '#4e937f'), (289, '#6388ab')]:
        p.append(f'<path d="M111 {yy}H164" stroke="{color}" stroke-width="5" stroke-linecap="round"/>')
    text(p, 207, 247, '领域合成数据', 27, True)
    text(p, 207, 285, '家庭指令＋设备动作＋回复', 21, color=MUTED)
    text(p, 207, 322, '为联合任务提供监督', 20, color='#438573')
    architecture_arrow(p, 'M525 274H640')
    for dx, dy in [(-10, -10), (-5, -5), (0, 0)]:
        rect(p, 674+dx, 228+dy, 352, 99, '#ffffff', '#a5b5ca')
    text(p, 697, 266, '小语言模型领域微调', 26, True)
    text(p, 697, 302, '同一模型学习命令与回复', 21, color=MUTED)
    architecture_arrow(p, 'M1043 274H1162')
    text(p, 1213, 248, '面向资源约束部署', 27, True)
    text(p, 1213, 285, '训练后量化，形成多精度版本', 21, color=MUTED)
    for x, label, color in [(1214, '16位', '#6878a4'), (1346, '8位', '#4d8d79'), (1478, '4位', '#ad844d')]:
        rect(p, x, 308, 109, 35, '#ffffff', color)
        text(p, x+24, 333, label, 20, True, color)
    # 中文：中层以同一个本地模型为视觉中心，两条输出来自同一次生成。
    text(p, 78, 427, '④—⑤  本地家庭助手', 20, True, '#6b7890')
    p.append('<path d="M1268 348V365H1532V348M1400 348V365" fill="none" stroke="#7c6aa5" stroke-width="2" stroke-dasharray="7 5"/>')
    p.append('<path d="M1400 365V400H1064V471" fill="none" stroke="#7c6aa5" stroke-width="2.5" stroke-dasharray="7 5" marker-end="url(#arch-weights)"/>')
    text(p, 1170, 392, '部署到本地CPU', 17, color='#7c6aa5')
    text(p, 95, 529, '用户自然语言需求', 26, True)
    rect(p, 89, 556, 354, 109, '#f7f9fc', '#afc1d3')
    text(p, 113, 600, '“打开客厅的灯。”', 27)
    text(p, 113, 638, '每次请求，一次模型生成', 20, color=MUTED)
    architecture_arrow(p, 'M451 610H583')
    # 中文：芯片轮廓表达CPU承载模型，不暗示GPU或云端参与在线推理。
    rect(p, 593, 483, 556, 240, '#eff2fa', '#9eadd0')
    rect(p, 612, 502, 518, 202, '#ffffff', '#bbc6db')
    for x in range(627, 1133, 47):
        p.append(f'<path d="M{x} 474V483M{x} 723V734" stroke="#8b9db9" stroke-width="3"/>')
    for y in range(510, 710, 36):
        p.append(f'<path d="M582 {y}H593M1149 {y}H1160" stroke="#8b9db9" stroke-width="3"/>')
    text(p, 709, 548, '端侧小语言模型', 32, True)
    text(p, 721, 587, 'Qwen2.5 · 本地CPU', 23, color='#7c6aa5')
    # 中文：简化神经网络图只表达共享模型，未增加论文没有的两个专用输出头。
    for ax, ay, bx, by in [(647, 616, 683, 632), (647, 651, 683, 632), (683, 632, 720, 616), (683, 632, 720, 651)]:
        p.append(f'<path d="M{ax} {ay}L{bx} {by}" stroke="#a8b6ce" stroke-width="1.6"/>')
    for x, y in [(647, 616), (647, 651), (683, 632), (720, 616), (720, 651)]:
        p.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#7e8eb1"/>')
    text(p, 756, 631, '理解指令  ＋  生成回复', 25, True)
    text(p, 756, 671, '一个模型，两项能力', 21, color=MUTED)
    architecture_arrow(p, 'M1163 610H1258')
    text(p, 1177, 590, '同一回答', 17, color=MUTED)
    p.append('<path d="M1260 610H1280M1280 552V679" fill="none" stroke="#53667b" stroke-width="2"/>')
    architecture_arrow(p, 'M1280 552H1320')
    architecture_arrow(p, 'M1280 679H1320')
    rect(p, 1332, 502, 389, 99, '#f0f5fb', '#afc3d8')
    text(p, 1354, 542, '设备控制命令', 27, True, '#4878a2')
    text(p, 1354, 579, '设备＋服务，供后端程序使用', 20, color=MUTED)
    rect(p, 1332, 630, 389, 99, '#eff7f3', '#aecfbe')
    text(p, 1354, 670, '自然语言回复', 27, True, '#438573')
    text(p, 1354, 707, '面向用户说明意图或操作', 20, color=MUTED)
    # 中文：下层覆盖论文三类证据，不重复展开测试题量或代码级指标。
    p.append('<path d="M78 782H1722" stroke="#d6dee9" stroke-width="1.5"/>')
    text(p, 78, 821, '⑥  实验验证', 23, True)
    architecture_arrow(p, 'M1108 737V769H1198V843', 'profile')
    text(p, 1220, 771, '检验整体方案的收益与代价', 17, color=MUTED)
    for x, title, lines, color in [
        (89, '联合任务效果', ['设备与服务是否正确', '回复是否保留语义与可读性'], '#4878a2'),
        (650, '量化与资源取舍', ['不同精度下的任务效果', 'CPU耗时与内存约束'], '#7c6aa5'),
        (1211, '实际表达的泛化', ['合成查询、真实用户查询', '域外设备或服务请求'], '#438573')]:
        p.append(f'<path d="M{x} 854H{x+494}" stroke="{color}" stroke-width="4"/>')
        text(p, x+10, 893, title, 26, True, color)
        for j, line in enumerate(lines):
            text(p, x+10, 928+j*32, line, 21, color=MUTED)
    text(p, 89, 1014, '对照：SVC / DistilBERT分类器＋模板回复。整篇论文验证的是“本地联合任务可行性＋量化取舍＋泛化表现”。', 19, color=MUTED)
    return save_svg(p, '10_OnDevice_论文整体总览', '整篇论文视角：领域数据、微调与量化用于构建端侧模型；在线同一次生成同时提供设备控制命令和文字回复；实验从联合任务效果、量化资源取舍与真实／域外查询泛化三方面验证。编号范围对应后面的①—⑥细化架构。三种精度均为部署备选；中文需求为阅读示意，不表示原文测试语言。', revision=2)


def paper():
    """中文：以模型、联合监督目标、精度分支与CPU单次生成组织科研论文架构图。"""
    p = canvas('On-Device LLMs', 990)
    text(p, 358, 58, '联合指令理解与回复生成的端侧模型架构', 28, True)
    text(p, 60, 104, '一个自回归小模型：学习设备／服务映射，同时生成自然语言回复', 22, color=MUTED)
    for kind, color in [('flow', '#53667b'), ('weights', '#7c6aa5'), ('supervision', '#438573'), ('profile', '#929dac')]:
        p.append(f'<defs><marker id="arch-{kind}" markerWidth="9" markerHeight="9" refX="8" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="{color}"/></marker></defs>')
    # 中文：训练区以浅底分组，内部使用数据页、模型堆叠和权重矩阵区分组件。
    rect(p, 50, 140, 1700, 325, '#f7f9fc', '#dbe2eb')
    text(p, 70, 170, 'OFFLINE  /  离线学习与压缩', 18, True, '#66768c')
    text(p, 85, 211, '① 准备领域数据', 25, True)
    text(p, 525, 211, '② 联合监督微调', 25, True)
    text(p, 1190, 211, '③ 生成部署版本', 25, True)
    rect(p, 107, 225, 294, 175, '#edf2f7', '#c5d0dd')
    rect(p, 100, 232, 294, 175, '#f6f9fc', '#c5d0dd')
    rect(p, 92, 239, 294, 175)
    text(p, 109, 267, '用户原句 u', 19, True)
    text(p, 109, 295, 'Turn on the living room light.', 17, limit=260)
    p.append('<path d="M108 310H369" stroke="#d8e0e9"/>')
    text(p, 109, 335, '监督答案 y', 19, True, '#438573')
    text(p, 109, 365, '设备＋服务', 20, True, '#4878a2')
    text(p, 248, 365, '文字回复', 20, True, '#438573')
    text(p, 109, 395, '同一个答案中的两部分', 16, color=MUTED)
    text(p, 92, 441, '训练 33,361  /  测试 2,435', 18, color=MUTED)
    architecture_arrow(p, 'M405 292H651')
    text(p, 455, 274, '聊天序列', 18, color=MUTED)
    text(p, 472, 326, '[ u ; y ]', 23, True)
    for dx, dy in [(-12, -12), (-6, -6), (0, 0)]:
        rect(p, 670+dx, 257+dy, 310, 109, '#ffffff', '#9dabc1')
    for x in range(694, 957, 29):
        p.append(f'<rect x="{x}" y="275" width="20" height="8" rx="2" fill="#d9e3ef"/>')
    text(p, 697, 318, 'Qwen2.5', 27, True)
    text(p, 697, 347, '0.5B / 1.5B', 21, color=MUTED)
    text(p, 894, 347, 'θ', 23, True, '#7c6aa5')
    text(p, 590, 384, '常规SFT目标（示意）', 17, color='#438573')
    rect(p, 575, 392, 465, 49, '#edf6f1', '#a9cbbd')
    text(p, 591, 423, 'L_SFT = −Σ log pθ(y_t | u, y_<t)', 20, color='#35725f', limit=430)
    architecture_arrow(p, 'M405 361V416H565', 'supervision')
    architecture_arrow(p, 'M825 390V374', 'supervision')
    text(p, 850, 387, '更新 θ', 16, color='#438573')
    architecture_arrow(p, 'M993 305H1138')
    text(p, 1008, 282, '训练后权重', 17, color=MUTED)
    # 中文：三条精度支路来自同一训练模型，部署只选择其中一条。
    for y, title, color in [(249, '16位原始权重', '#6775a2'), (319, '8位量化权重', '#4b8b79'), (389, '4位量化权重', '#ae8249')]:
        architecture_arrow(p, f'M1140 305H1170V{y}H1200')
        rect(p, 1210, y-25, 380, 51, '#ffffff', '#c6d0dc')
        matrix_icon(p, 1226, y-16, color)
        text(p, 1310, y+8, title, 22, True, color)
        p.append(f'<path d="M1590 {y}H1650" fill="none" stroke="#7c6aa5" stroke-width="2" stroke-dasharray="6 5"/>')
    text(p, 1230, 440, '原文量化：bitsandbytes', 18, color=MUTED)
    architecture_arrow(p, 'M1650 249V490H800V620H615V639', 'weights')
    text(p, 1300, 482, '部署选其中一种', 17, color='#7c6aa5')
    text(p, 70, 558, 'ONLINE  /  每条请求仅一次模型生成', 18, True, '#66768c')
    text(p, 466, 598, '④ 纯CPU推理', 25, True)
    text(p, 850, 598, '⑤ 联合输出命令与回复', 25, True)
    text(p, 1375, 598, '⑥ 分别评测动作与回复', 25, True)
    text(p, 88, 636, '用户原句 u', 20, True)
    rect(p, 78, 656, 297, 99, '#f7f9fc', '#c5d0dd')
    text(p, 98, 691, 'Turn on the', 22)
    text(p, 98, 724, 'living room light.', 22)
    architecture_arrow(p, 'M378 705H478')
    # 中文：CPU芯片内承载同一自回归模型，输出字段没有画成两个独立模型头。
    for x in range(515, 731, 30):
        p.append(f'<path d="M{x} 641V652M{x} 770V782" stroke="#7f91aa" stroke-width="3"/>')
    for y in range(673, 759, 25):
        p.append(f'<path d="M478 {y}H491M739 {y}H752" stroke="#7f91aa" stroke-width="3"/>')
    rect(p, 491, 652, 248, 118, '#edf2fa', '#8093af')
    rect(p, 510, 670, 210, 78, '#ffffff', '#aebdd0')
    text(p, 528, 702, 'Qwen2.5', 24, True)
    text(p, 528, 731, '部署权重 θq', 20, color='#7c6aa5')
    text(p, 478, 817, '2／4核CPU · 8GB RAM', 19, color=MUTED)
    text(p, 478, 846, '原文未披露设备型号', 17, color=MUTED)
    architecture_arrow(p, 'M754 705H829')
    text(p, 754, 688, '一次生成', 16, color=MUTED)
    rect(p, 840, 645, 460, 197, '#ffffff', '#aab8cb')
    text(p, 860, 677, '同一条JSON答案序列  ŷ', 19, True, '#66768c')
    p.append('<path d="M858 690H1282" stroke="#d8e0e9"/>')
    text(p, 860, 720, 'service: light.turn_on', 21, True, '#4878a2')
    text(p, 860, 758, 'device: light.living_room', 21, True, '#4878a2')
    text(p, 860, 803, 'assistant: "Turning it on."', 21, True, '#438573')
    text(p, 850, 876, '同一套参数学习命令字段与自然回复', 18, color=MUTED)
    architecture_arrow(p, 'M1305 705H1370')
    rect(p, 1380, 645, 340, 197, '#ffffff', '#c5d0dd')
    for y in [710, 773]:
        p.append(f'<path d="M1397 {y}H1704" stroke="#e0e6ed"/>')
    text(p, 1398, 674, '设备＋服务', 21, True, '#4878a2')
    text(p, 1398, 700, '精确匹配独立标签', 17, color=MUTED)
    text(p, 1398, 737, '文字回复', 21, True, '#438573')
    text(p, 1398, 764, 'BERTScore', 17, color=MUTED)
    text(p, 1398, 801, '推理开销', 21, True)
    text(p, 1398, 830, '耗时、内存取舍', 17, color=MUTED)
    architecture_arrow(p, 'M1545 858V845', 'supervision')
    text(p, 1385, 882, '测试标签＋参考回复', 18, color='#438573')
    text(p, 1385, 906, '合成／真实用户／域外查询', 16, color=MUTED)
    architecture_arrow(p, 'M752 752H790V926H1738V810H1725', 'profile')
    text(p, 808, 918, 'CPU实测', 16, color='#8291a2')
    rect(p, 78, 866, 505, 61, '#faf9f5', '#d5cbb8', True)
    text(p, 94, 891, '分类对照：SVC / DistilBERT', 18, True, '#847557')
    text(p, 94, 915, '只预测设备与服务，文字回复使用模板', 17, color=MUTED)
    text(p, 60, 965, '依据原文§3–4梳理，①—⑥与正文对齐；示例字段仅用于说明架构，本图未加入本地Qwen3与LoRA替换。', 18, color=MUTED)
    return save_svg(p, '10_OnDevice_论文核心架构', '科研论文风格原文架构：数据与监督答案、共享自回归小模型、联合next-token损失、同源三种精度权重、CPU单次生成、联合答案及独立评测。实线为数据流，紫色虚线为部署权重，绿色虚线为监督或独立标签。损失是常规SFT目标示意，原文没有单列该公式。', revision=3)


def example():
    """中文：从真实CPU轨迹选一道微调改善题，完整引用实际字段，不编造示例成绩。"""
    base = {r['id']: r for r in read_rows('base_f16')}
    sft = read_rows('sft_q4')
    candidates = [r for r in sft if r['family'] == 'synthetic' and r['grade']['action_correct'] and not base[r['id']]['grade']['action_correct']]
    # 中文：优先选择客厅吸顶灯这一易读例子；只影响讲解，不影响全题统计。
    row = next((r for r in candidates if r['id'] == 'T054'), None)
    if row is None:
        row = min(candidates or [r for r in sft if r['grade']['action_correct']], key=lambda r: len(r['command']) + len(r['response']['content']))
    save(OUT / 'example.json', {'case': row, 'base': base[row['id']]}, '主文实例图优先取T054客厅吸顶灯：Q4正确且基座错误，便于理解设备与动作。只用于讲解，不替代全部结果。')
    cfg = load(OUT / 'training_complete.json')
    q = row['grade']['parsed']
    p = canvas('本地实例 ' + row['id'] + '：沿同一①—⑥看数据怎样变成CPU回答', 1060)
    text(p, 60, 108, '离线复现：公开数据清洗 → Qwen3-0.6B领域LoRA → 同源GGUF部署版本', 23, color=MUTED)
    box(p, 60, 150, '① 准备领域数据', ['1536条训练／96条验证', '128基础＋32扰动＋29新说法', '标签：'+row['expected']['service']+' → '+row['expected']['device']], '#f0f7f3', height=250, size=22)
    box(p, 640, 150, '② 联合监督微调', ['本地Qwen3-0.6B，LoRA r16', '固定2轮，仅答案位置参与训练', f'训练耗时 {cfg["seconds"]:.1f} 秒；测试不反馈修正'], '#f0f7f3', height=250, size=22)
    box(p, 1220, 150, '③ 生成部署版本', ['同一检查点：F16／Q8_0／Q4_0', '本例实际使用Q4_0', '同时保留未微调F16与传统分类对照'], '#f0f7f3', height=250, size=22)
    arrow(p, 'M580 270H633')
    arrow(p, 'M1160 270H1213')
    arrow(p, 'M1480 400V445H320V515')
    user_lines = ['System：输出service、device、assistant；一句英文回复。', 'User：'+row['command']]
    if row['id'] == 'T054':
        user_lines.append('中文释义：打开客厅吸顶灯')
    user_lines.append('4线程，单并发；GPU卸载0层')
    box(p, 60, 525, '④ 纯CPU推理', user_lines, height=295, size=22)
    box(p, 640, 525, '⑤ 联合输出命令与回复', ['service：'+q['service'], 'device：'+q['device'], 'assistant：'+q['assistant']], height=295, size=22)
    box(p, 1220, 525, '⑥ 分别评测动作与回复', ['设备与服务均匹配冻结标签：正确', '回复语义另行检查，非空不等于正确', f'本次请求墙钟：{row["seconds"]:.3f}秒', '模型收到的提示里没有标准答案'], height=295, size=22)
    arrow(p, 'M580 675H633')
    arrow(p, 'M1160 675H1213')
    rect(p, 60, 870, 1680, 135, '#faf8f4', '#ccbfa7')
    text(p, 82, 907, '未微调基座在同一道题的原始回答（节选）', 23, True)
    snippet = base[row['id']]['response']['content'].replace('\n', ' ')[:155]
    for i, line in enumerate(wrap(snippet, 21, 1610)[:2]):
        text(p, 82, 944 + i * 30, line, 21)
    return save_svg(p, '10_OnDevice_真实例题全流程', '本例全部输入输出来自本轮冻结数据和CPU原始轨迹。①—⑥与论文架构图同名；模型、微调方法和量化实现的替换在图上明确标出。')


def read_rows(group):
    """中文：只读取已完成的逐题轨迹，用来生成示例和结果图。"""
    return [json.loads(line) for line in (OUT / 'cpu' / group / 'results.jsonl').read_text('utf-8').splitlines() if line.strip()]


def results():
    """中文：用真实冻结成绩绘制动作准确率、CPU延迟和进程RSS对照。"""
    groups = [('svc', 'SVC＋模板'), ('base_f16', '基座 F16'), ('sft_f16', '微调 F16'), ('sft_q8', '微调 Q8'), ('sft_q4', '微调 Q4')]
    p = canvas('本机实测：控制命令正确率、CPU延迟与服务进程内存', 960)
    text(p, 60, 108, '同一冻结数据｜128条基础题、32条扰动、29条新说法；后两类是关联变体，分开看', 23, color=MUTED)
    rect(p, 55, 155, 1010, 700, '#fbfcfe')
    rect(p, 1095, 155, 650, 700, '#fbfcfe')
    text(p, 80, 198, '设备＋服务联合正确率', 27, True)
    text(p, 1120, 198, '4线程、单并发，提示缓存关闭', 25, True)
    for i, (family, label) in enumerate([('synthetic', '基础题'), ('noisy', '扰动'), ('paraphrase', '新说法')]):
        rect(p, 270 + i * 230, 220, 22, 18, COLORS[i], COLORS[i])
        text(p, 302 + i * 230, 237, label, 21)
    for i, (group, label) in enumerate(groups):
        s = load(OUT / 'cpu' / group / 'summary.json')['metrics']
        y = 310 + i * 100
        text(p, 80, y + 20, label, 24, True)
        for j, family in enumerate(['synthetic', 'noisy', 'paraphrase']):
            score = s[family]['action_correct'] / s[family]['n']
            rect(p, 270, y - 12 + j * 22, 630 * score, 16, COLORS[j], COLORS[j])
            text(p, 280 + 630 * score, y + 2 + j * 22, f'{score*100:.1f}%', 18)
        latency = s['all']['p50_seconds']
        text(p, 1120, y + 12, label, 23, True)
        text(p, 1315, y + 12, f'P50 {latency:.3f} 秒', 22)
        if group != 'svc':
            server = load(OUT / 'cpu' / group / 'server_evidence.json')
            text(p, 1315, y + 46, f'RSS峰值 {server["peak_rss_mib"]:.0f} MiB', 21, color=MUTED)
        else:
            text(p, 1315, y + 46, '分类器回复固定为模板', 20, color=MUTED)
    text(p, 80, 826, '严格匹配真实生成的service与device；未进行错误反馈重答。', 21, color=MUTED)
    text(p, 60, 906, 'CPU：Intel Core Ultra 5 225H。RSS为服务进程树采样峰值；模型加载单列，不计入上述单题P50。', 22, color=MUTED)
    return save_svg(p, '10_OnDevice_测试结果对照', '所有数值读取CPU冻结结果。动作正确与回复质量分开，不能用一句流畅回复证明设备命令正确。量化取舍只解释本机GGUF实现。')


def main():
    """中文：分阶段绘图；完整绘图要求CPU主实验已经完成。"""
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--paper-only', action='store_true')
    modes.add_argument('--overview-only', action='store_true')
    args = parser.parse_args()
    figures = load(OUT / 'figures.json') if (OUT / 'figures.json').exists() else {}
    if args.overview_only or not args.paper_only:
        figures['overview'] = overview()
    if not args.overview_only:
        figures['paper'] = paper()
    if not args.paper_only and not args.overview_only:
        figures.update(example=example(), results=results())
    save(OUT / 'figures.json', figures, '本轮新版本SVG文件名；预览PNG用于检查，正文直接显示SVG。')
    if args.paper_only:
        # 中文：只替换主文的细化架构，保留整体总览、例题和结果图，不触碰实验数据。
        doc = ASSETS.parent / '10_OnDeviceLLMs_Qwen06B微调与纯CPU复现.md'
        if doc.exists():
            body = doc.read_text('utf-8')
            body, count = re.subn(r'(!\[论文核心架构\]\(assets/)[^)]+(\))',
                                  lambda m: m[1] + figures['paper'] + m[2], body, count=1)
            # 中文：细化图已移出正文时只生成归档，不自动重新插入。
            if count:
                body = re.sub(r'^最后修改：[^\n]+', '最后修改：' + stamp() + '（Asia/Shanghai）', body, count=1)
                doc.write_text(body, encoding='utf-8')
    print(figures)


if __name__ == '__main__':
    main()
