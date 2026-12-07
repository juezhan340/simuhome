"""中文：读取两次真实CLI记录，绘制包含偏好检索if/else与反馈写入的完整编排图。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import importlib.util
import json
import re
import cairosvg

ASSETS = Path(__file__).resolve().parent
DOCS = ASSETS.parent
PROJECT = DOCS.parents[1]


def main():
    """中文：核对首次未命中与下次命中拒绝，生成新版本图并刷新文档已有图位。"""
    source = PROJECT / 'adahome_lite_demo/outputs/interactive_demo'
    first = json.loads((source / 'demo_1795960700618524200_pending.json').read_text('utf-8'))
    second = json.loads((source / 'demo_1795960718895988800_pending.json').read_text('utf-8'))
    assert not first['retrieval']['hit'] and first['decision'] == 'correct'
    assert first['execution']['after']['living_room_television']['status'] == 'on'
    assert second['retrieval']['hit'] and second['generation'] is None
    assert second['decision'] == 'reject' and 'execution' not in second
    assert second['retrieval']['probabilities']['living_room_light'] == 0
    assert first['command'] == second['command']
    spec = importlib.util.spec_from_file_location('adahome_full_style', ASSETS / '2_生成AdaHome编排与上下文图.py')
    style = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(style)
    node, arrow, label = style.node, style.arrow, style.label
    labels = style.LABELS
    now = datetime.now(ZoneInfo('Asia/Shanghai'))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    name = '2.1_AdaHome_完整编排与偏好闭环_v2_' + now.strftime('%Y%m%d_%H%M%S')
    svg, png = ASSETS / (name + '.svg'), ASSETS / (name + '_preview.png')
    if svg.exists() or png.exists():
        raise FileExistsError('拒绝覆盖旧图')
    p = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1640" viewBox="0 0 1440 1640">',
        '<title>AdaHome完整编排：检索偏好是内部步骤，按命中与否分流，再确认执行并更新历史</title>',
        '<style>text{font-family:"Microsoft YaHei",sans-serif;fill:#20364c}.title{font-size:40px;font-weight:700}.head{font-size:34px;font-weight:700}.body{font-size:30px}.note{font-size:29px;fill:#526982}</style>',
        '<defs><marker id="normal" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#8195ab"/></marker><marker id="green" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#50907b"/></marker></defs>',
        '<rect width="1440" height="1640" fill="#f5f7fb"/>',
    ]
    label(p, 35, 53, 'AdaHome完整工作流：先查偏好，按命中与否分支', 'title')
    label(p, 35, 98, '宿主Python控制顺序；紫色调用同一Qwen，绿色由程序检索、预测或保存记忆。', 'note')
    node(p, 35, 125, 1370, 130, labels['input'], [
        '真实原句：我想准备看电影了，帮我弄一下。首次没有历史；下一次已有已确认偏好。',
    ], '#eaf1fb')
    arrow(p, 'M335 255V292')
    node(p, 35, 305, 600, 190, labels['extract'], [
        '输入：提取提示＋原句。',
        '两次真实输出均为movie night。',
        '失败时，宿主回退到③规划路径。',
    ], '#eeeefa')
    node(p, 710, 305, 695, 190, labels['retrieve'], [
        '输入：意图＋本用户历史＋当前时间。',
        '首次：hit=false，没有历史反馈。',
        '下次：hit=true，取到1条电影偏好。',
    ], '#edf6f1')
    arrow(p, 'M635 400H695')
    arrow(p, 'M1055 495V530H360V575')
    label(p, 380, 560, 'if 未命中：首次走左侧', 'note')
    arrow(p, 'M1055 495V575', True)
    label(p, 1070, 560, 'else 命中：下次走右侧', 'note')
    node(p, 35, 590, 650, 175, labels['classify'], [
        '输入：分类提示＋原句。',
        '首次实际返回AMBIGUOUS。',
    ], '#eeeefa')
    arrow(p, 'M360 765V802')
    node(p, 35, 815, 650, 205, labels['plan'], [
        '输入：能力约束＋当前状态＋原句。',
        'DIRECT直接JSON；其他用短草稿。',
        '首次实际：Draft＋Action，只开灯。',
    ], '#eeeefa')
    node(p, 755, 590, 650, 430, labels['predict'], [
        '读取用户已确认的那1条电影历史。',
        '历史选择：电视on、客厅灯off。',
        '预测：电视on概率1，灯on概率0。',
        '动作提议：电视on、客厅灯off。',
        '跳过③分类和④草稿规划。',
        'generation=null；本轮只调用②a。',
    ], '#edf6f1')
    arrow(p, 'M360 1020V1050H720V1072')
    arrow(p, 'M1080 1020V1050H720V1072', True)
    node(p, 35, 1085, 1370, 135, labels['validate'], [
        '模型输出先过格式／接口检查；获准动作执行前再校验。CLI两条路径都先preview。',
    ], '#eaf1fb')
    arrow(p, 'M720 1220V1243H360V1262')
    node(p, 35, 1275, 650, 220, labels['confirm'], [
        '首次：纠正为电视on、灯off。',
        '下次：选择reject，设备保持原值。',
        '同意／合法纠正走右侧；拒绝停止。',
    ], '#fff3e7')
    node(p, 755, 1275, 650, 220, labels['execute'] + '；' + labels['save'], [
        '⑦提交合法动作，读取执行后状态。',
        '⑧保存意图、最终动作与时间。',
        '首次存1条；下次拒绝后仍为1条。',
    ], '#edf6f1')
    arrow(p, 'M685 1380H740')
    arrow(p, 'M1405 1380H1420V400H1407', True)
    label(p, 35, 1550, '偏好检索内置在完整工作流；90题单轮禁用记忆是评测配置，不是本图的正常分支。', 'note')
    label(p, 35, 1600, '两次均为真实CLI记录：首次纠正后执行；下一次命中但拒绝，不产生第二次执行或记忆。', 'note')
    svg.write_text('\n'.join(p + ['</svg>']), encoding='utf-8')
    cairosvg.svg2png(url=str(svg), write_to=str(png), scale=1.5)
    svg.with_suffix('.中文.md').write_text(
        f'最后修改：{stamp}（Asia/Shanghai）\n\n# 完整工作流与偏好闭环\n\n'
        '依据真实CLI首次demo_1795960700618524200与下次demo_1795960718895988800记录重绘。'
        '①—⑧沿用02文档执行编号，②拆为意图提取和程序检索；未命中才走③④，命中由程序预测动作并跳过③④。'
        '两次均提取movie night；首次模型只提议开灯，用户纠正后才执行电视on、灯off并存1条；下次命中后拒绝，未执行也未写记忆。'
        'CLI对全部提议先preview；正式单轮按类别确认的差异由正文单独说明。图不把评测关闭记忆画成正常业务开关。'
        '末尾回线表示写入的历史供下次使用，不是当前请求自动重复运行。\n', encoding='utf-8')
    doc = DOCS / '2.1_AdaHome_三次调用的完整提示词与输出.md'
    content = doc.read_text('utf-8')
    pattern = r'<!-- figure:2_1_full_workflow -->[\s\S]*?<!-- /figure -->'
    if re.search(pattern, content):
        block = f'<!-- figure:2_1_full_workflow -->\n![AdaHome完整工作流与两次电影需求的偏好闭环](assets/{png.name})\n\n[打开SVG](assets/{svg.name})\n<!-- /figure -->'
        content = re.sub(pattern, lambda _: block, content)
        content = re.sub(r'^最后修改：[^\n]*', '最后修改：' + stamp + '（Asia/Shanghai）', content, count=1)
        doc.write_text(content, encoding='utf-8')
    print(svg.name)
    print(png.name)


if __name__ == '__main__':
    main()
