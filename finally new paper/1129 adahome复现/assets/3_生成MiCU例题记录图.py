"""中文：读取冻结测试题与规格，生成大字号的设备记录关系图及PNG预览。"""

from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
import json
import xml.etree.ElementTree as ET

import cairosvg
from PIL import ImageFont


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
DATA = PROJECT / 'micu_token_demo' / 'data'
WIDTH, HEIGHT = 1120, 1225
FONT = Path('C:/Windows/Fonts/msyh.ttc')
BOLD_FONT = Path('C:/Windows/Fonts/msyhbd.ttc')


def label(parts, x, y, value, size=32, bold=False, color='#20334a'):
    """中文：绘制可选中的SVG文字，并检查文本没有越过画布边缘。"""
    font = ImageFont.truetype(str(BOLD_FONT if bold else FONT), size)
    assert x + font.getlength(value) <= WIDTH - 24, value
    weight = '700' if bold else '400'
    parts.append(
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
        f'fill="{color}">{escape(value)}</text>'
    )


def panel(parts, x, y, width, height, fill, stroke='#c4d0df'):
    """中文：绘制分区卡片，区分设备记录、模型输入和程序保留材料。"""
    parts.append(
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
        f'rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    )


def device_card(parts, x, device, spec):
    """中文：在同一张卡片中展示具体设备、登记规格与压缩token。"""
    panel(parts, x, 235, 516, 420, '#ffffff')
    label(parts, x + 20, 280, f'设备记录：{device["room"]}阅读灯', 34, True)
    rows = [
        f'设备ID：{device["id"]}',
        f'power={str(device["state"]["power"]).lower()}，brightness={device["state"]["brightness"]}',
        f'spec_id：{device["spec_id"]}',
    ]
    for index, value in enumerate(rows):
        font = ImageFont.truetype(str(FONT), 30)
        assert font.getlength(value) <= 476, value
        label(parts, x + 20, 326 + 44 * index, value, 30)
    parts.append(f'<path d="M{x+20} 434H{x+496}" stroke="#d5dce6" stroke-width="2"/>')
    label(parts, x + 20, 478, f'查规格：{spec["id"]}', 32, True)
    label(parts, x + 20, 522, f'brightness：整数{spec["low"]}～{spec["high"]}', 30)
    label(parts, x + 20, 566, 'power：布尔开关', 30)
    label(parts, x + 20, 616, f'压缩为 {spec["token"]}', 32, True, '#136d64')


def main():
    """中文：读取实际数据生成新版本图，不调用模型、不修改实验结果。"""
    case = next(
        item for item in json.loads((DATA / 'test.json').read_text(encoding='utf-8'))
        if item['id'] == 'test_light_max_00_1'
    )
    specs = {
        item['id']: item
        for item in json.loads((DATA / 'specs.json').read_text(encoding='utf-8'))
    }
    now = datetime.now(timezone(timedelta(hours=8)))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    stem = f'3_MiCU_例题记录与规格映射_v1_{now:%Y%m%d_%H%M%S}'
    svg = ROOT / (stem + '.svg')
    png = ROOT / (stem + '_preview.png')
    assert not svg.exists()
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
        '<title>⑥正式测试题：设备、规格与评分记录</title>',
        '<desc>dev为具体设备ID，light为内部规格编号，特殊token替代完整静态规格。评分材料不随请求发送。</desc>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#687e99"/></marker></defs>',
        '<g font-family="Microsoft YaHei, sans-serif">',
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#f4f7fb"/>',
    ]
    label(parts, 32, 52, '⑥正式测试题：设备、规格与评分记录', 40, True)
    label(parts, 32, 98, f'题号 {case["id"]}｜类别 light｜模型权重已固定', 30)
    panel(parts, 32, 128, 1056, 84, '#e8f0ff')
    label(parts, 52, 181, f'用户指令：{case["command"]}', 34, True)
    for x, device in zip((32, 572), case['devices']):
        device_card(parts, x, device, specs[device['spec_id']])
    parts.append('<path d="M290 655V680H560M830 655V680H560V704" fill="none" stroke="#687e99" stroke-width="3" marker-end="url(#arrow)"/>')
    panel(parts, 32, 710, 1056, 160, '#e6f4ed', '#9cc9af')
    label(parts, 52, 755, '发给模型：用户指令＋设备ID、房间、名称、当前状态', 32, True)
    label(parts, 52, 801, 'spec字段：填完整规格说明，或对应的特殊token。', 32)
    label(parts, 52, 846, '设备ID保留；spec_id内部编号不直接发送。', 30)
    panel(parts, 32, 895, 1056, 224, '#fff3df', '#e1c28f')
    label(parts, 52, 939, '评分侧保留：出题标签与独立预期（不发给模型）', 34, True)
    label(parts, 52, 982, f'intent={case["intent"]}；target_room={case["target_room"]}', 30)
    label(parts, 52, 1025, f'句式 phrase_template：{case["phrase_template"]}', 30)
    expected = json.dumps(case['expected'], ensure_ascii=False, separators=(',', ':'))
    label(parts, 52, 1068, f'expected：{expected}', 30)
    label(parts, 52, 1103, '预先确定：客厅设备dev_905＋light_1上限10＋最大值意图。', 30)
    label(parts, 32, 1162, '共同约束：关机也可设置目标亮度，且不自动改变power。', 30)
    label(parts, 32, 1203, '超出范围不生效；规格token不含设备身份、房间或当前状态。', 30)
    parts += ['</g>', '</svg>']
    source = '\n'.join(parts)
    ET.fromstring(source)
    svg.write_text(source, encoding='utf-8')
    cairosvg.svg2png(url=str(svg), write_to=str(png))
    (ROOT / (stem + '.中文.md')).write_text(
        f'最后修改：{stamp}（Asia/Shanghai）\n\n'
        '# 3 MiCU例题记录与规格映射配图说明\n\n'
        '本图读取冻结测试题test_light_max_00_1与light_0、light_1的实际记录。'
        '保留设备ID、房间、名称、当前状态、规格编号、动作范围与token映射；'
        '题号、类别、句式、意图、目标房间和完整expected在图中展示。'
        '静态规格中文说明精简为动作、类型、范围与电源约束，完整原文仍保存在specs.json。\n\n'
        '绿色区域为作答输入范围，黄色区域只供外围评测程序保存与评分。'
        '本图不表示参数训练，也不表示HA实际设备执行。最小字号30px。\n\n'
        f'![PNG预览]({png.name})\n', encoding='utf-8'
    )
    print(f'SVG={svg}')
    print(f'PNG={png}')


if __name__ == '__main__':
    main()
