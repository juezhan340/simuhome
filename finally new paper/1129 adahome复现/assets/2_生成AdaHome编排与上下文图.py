"""中文：依据电影指令已保存请求，绘制宿主编排、独立messages与记忆分支，不重跑实验。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import json
import importlib.util
import re
import cairosvg

ASSETS = Path(__file__).resolve().parent
DOCS = ASSETS.parent
PROJECT = DOCS.parents[1]
RAW = PROJECT / 'adahome_lite_demo/outputs/interactive_demo/demo_1795960700618524200/raw_calls'
# 中文：配图共享固定步骤名，②a模型提取、②b检索偏好历史、②c程序预测分别定义。
_term_spec = importlib.util.spec_from_file_location('adahome_terms', ASSETS / '2_工作流统一术语.py')
TERMS = importlib.util.module_from_spec(_term_spec)
_term_spec.loader.exec_module(TERMS)
LABELS = TERMS.LABELS


def node(parts, x, y, width, height, title, lines, fill):
    """中文：宽框内展示一个阶段的职责与可见材料，文字直接排版而不缩小字号。"""
    parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="15" fill="{fill}" stroke="#bdcfe0" stroke-width="2"/>')
    label(parts, x + 22, y + 44, title, 'head')
    for i, line in enumerate(lines):
        label(parts, x + 22, y + 91 + i * 42, line, 'body')


def label(parts, x, y, value, style='body'):
    """中文：将所有图中文字转义，避免JSON和不等号影响SVG结构。"""
    parts.append(f'<text x="{x}" y="{y}" class="{style}">{escape(value)}</text>')


def arrow(parts, path, green=False):
    """中文：主流程与记忆捷径分别标色，连线只经过卡片外的空隙。"""
    color = '#50907b' if green else '#8195ab'
    marker = 'green' if green else 'normal'
    parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="3" marker-end="url(#{marker})"/>')


def verify_requests():
    """中文：只读三份实际请求，确认各自独立、规划没有拼入前序回答。"""
    records = {}
    for suffix in ['extract', 'classify1', 'plan1']:
        p = RAW / f'demo_1795960700618524200_{suffix}.json'
        records[suffix] = json.loads(p.read_text('utf-8'))
        assert [m['role'] for m in records[suffix]['request']['messages']] == ['system', 'user']
    plan = records['plan1']['request']['messages'][1]['content']
    assert '设备状态：' in plan and '用户指令：' in plan
    assert 'movie night' not in plan and 'AMBIGUOUS' not in plan
    return records


def main():
    """中文：生成带时间的新图与PNG；只在已存在标记时刷新02文档的图片引用。"""
    records = verify_requests()
    now = datetime.now(ZoneInfo('Asia/Shanghai'))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    name = '2_AdaHome_宿主编排与上下文_v2_' + now.strftime('%Y%m%d_%H%M%S')
    svg = ASSETS / (name + '.svg')
    png = ASSETS / (name + '_preview.png')
    if svg.exists() or png.exists():
        raise FileExistsError('新图文件已存在，请勿覆盖旧版本')
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1600" viewBox="0 0 1440 1600">',
        '<title>AdaHome：宿主控制分支，每次模型调用独立组织上下文</title>',
        '<style>text{font-family:"Microsoft YaHei",sans-serif;fill:#20364c}.title{font-size:40px;font-weight:700}.head{font-size:34px;font-weight:700}.body{font-size:30px}.note{font-size:29px;fill:#526982}</style>',
        '<defs><marker id="normal" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#8195ab"/></marker><marker id="green" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#50907b"/></marker></defs>',
        '<rect width="1440" height="1600" fill="#f5f7fb"/>',
    ]
    label(parts, 35, 53, 'AdaHome：宿主编排工作流，按阶段组织模型上下文', 'title')
    label(parts, 35, 98, '紫色：同一个Qwen的不同提示；绿色：程序读写记忆；箭头：宿主控制的流程。', 'note')
    node(parts, 35, 125, 1370, 155, '论文依据：意图感知规划＋偏好适应', [
        '分类提示决定规划方式；偏好模块按语义相似度和时间加权预测设备状态。',
        '原文未给出与本次相同的逐次API请求；下方的调用与上下文边界来自实际代码。',
    ], '#eaf1fb')
    label(parts, 35, 328, '本次实现的控制者：宿主Python；Qwen不自主挑选工具或决定调用顺序。', 'head')
    node(parts, 35, 355, 1370, 115, LABELS['input'], [
        '本例原句：我想准备看电影了，帮我弄一下。当前12个设备均为off。',
    ], '#eaf1fb')
    arrow(parts, 'M460 470V510')
    node(parts, 35, 525, 850, 175, LABELS['extract'], [
        'system：提取提示；user：仅用户原句。',
        '返回：movie night；由宿主交给记忆检索。',
    ], '#eeeefa')
    node(parts, 950, 525, 455, 175, LABELS['retrieve'], [
        '读：意图＋已确认历史。',
        '返回：命中或未命中。',
    ], '#edf6f1')
    arrow(parts, 'M885 612H935')
    arrow(parts, 'M1177 700V725H460V762')
    label(parts, 475, 755, '未命中（本例）', 'note')
    arrow(parts, 'M1177 700V762', True)
    label(parts, 1220, 750, '命中', 'note')
    node(parts, 35, 775, 850, 175, LABELS['classify'], [
        'system：分类提示；user：仅用户原句。',
        '返回：AMBIGUOUS；宿主据此选择短草稿提示。',
    ], '#eeeefa')
    node(parts, 950, 775, 455, 175, LABELS['predict'], [
        '历史直接用于计算状态。',
        '跳过③④两次模型调用。',
    ], '#edf6f1')
    arrow(parts, 'M460 950V997')
    node(parts, 35, 1010, 850, 250, LABELS['plan'], [
        'system：设备能力＋宿主选定的输出要求。',
        'user：当前设备状态＋用户原句。',
        '本例输出：短草稿＋只打开客厅灯的动作。',
        '未拼入：意图、检索记录、分类回答原文。',
    ], '#eeeefa')
    node(parts, 950, 1010, 425, 250, '上下文怎样传递', [
        '意图 → 供程序检索。',
        '类别 → 选择规划提示。',
        '每次新组system＋user。',
        '前序对话不自动继承。',
    ], '#fff3e7')
    arrow(parts, 'M1177 950H1420V1290H760V1312', True)
    arrow(parts, 'M460 1260V1312')
    node(parts, 35, 1325, 1370, 155, '⑤检查动作提议；⑥确认、纠正或拒绝提议', [
        '⑦执行获准动作；⑧保存偏好历史。首次用户纠正为电视on、灯off后才执行。',
        '格式修正只回传该阶段上次回答与错误；最多纠正一次，不追加整条处理历史。',
    ], '#eaf5fa')
    label(parts, 35, 1530, '这是启用偏好的交互入口；90题单轮关闭记忆，分类分流组从③开始，另外两组直达④。', 'note')
    label(parts, 35, 1575, '三次调用共用Qwen1.7B权重、各有独立messages；原生thinking关闭，没有自主tools循环。', 'note')
    svg.write_text('\n'.join(parts + ['</svg>']), encoding='utf-8')
    cairosvg.svg2png(url=str(svg), write_to=str(png), scale=1.5)
    svg.with_suffix('.中文.md').write_text(
        f'最后修改：{stamp}（Asia/Shanghai）\n\n# AdaHome宿主编排与上下文图\n\n'
        '图上方概括原论文§3与§3.2；下方依据本地demo.py、pipeline.py、io_client.py与world_memory.py画实际编排。'
        '②分为②a模型提取与②b检索偏好历史，其他编号沿用02文档已有①—⑧。紫色卡片为同一Qwen的不同调用，绿色为程序读写记忆。'
        '首次调用没有历史，走③④；命中历史时程序直接加权计算动作。每次独立创建messages，分类只控制提示选择。\n\n'
        '只读依据：interactive_demo/demo_1795960700618524200/raw_calls的extract、classify1、plan1三份真实请求。'
        f'已核对{len(records)}份请求均只有system与user；规划user未含movie night或AMBIGUOUS。'
        '不运行模型、不改数据或评分，旧图继续保留。\n', encoding='utf-8')
    doc = DOCS / '2_AdaHome_从数据构建到执行评测的完整复现.md'
    content = doc.read_text('utf-8')
    pattern = r'<!-- figure:2_orchestration -->[\s\S]*?<!-- /figure -->'
    if re.search(pattern, content):
        block = f'<!-- figure:2_orchestration -->\n![AdaHome宿主编排与上下文传递](assets/{png.name})\n\n[打开SVG](assets/{svg.name})\n<!-- /figure -->'
        content = re.sub(pattern, lambda _: block, content)
        content = re.sub(r'^最后修改：[^\n]*', '最后修改：' + stamp + '（Asia/Shanghai）', content, count=1)
        doc.write_text(content, encoding='utf-8')
    print(svg.name)
    print(png.name)


if __name__ == '__main__':
    main()
