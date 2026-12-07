"""中文：将正式测试题与规格完整记录排成紧凑SVG，按用户要求缩小字号并保留全部字段。"""

from datetime import datetime, timedelta, timezone
from functools import lru_cache
from html import escape
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET

import cairosvg
from PIL import ImageFont


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
DATA = PROJECT / 'micu_token_demo' / 'data'
WIDTH = 1600
MARGIN = 32
CARD_WIDTH = (WIDTH - 2 * MARGIN - 24) // 2
MIN_SIZE = 22
FONT_SIZES = {30: 22, 32: 24, 34: 26, 36: 28, 42: 34}


@lru_cache(maxsize=32)
def font(size, bold=False):
    """中文：缓存中文字体，用真实字宽确定换行，避免切断英文属性名。"""
    name = 'msyhbd.ttc' if bold else 'msyh.ttc'
    return ImageFont.truetype(str(Path('C:/Windows/Fonts') / name), FONT_SIZES.get(size, size))


def wrap(value, width, size=32, bold=False):
    """中文：按中文单字和完整英文标识分词换行，不删除规格说明中的内容。"""
    output = []
    for paragraph in value.split('\n'):
        tokens = re.findall(r'<spec_token_\d+>|[A-Za-z0-9_]+|[^A-Za-z0-9_]', paragraph)
        current = ''
        for token in tokens:
            if current and font(size, bold).getlength(current + token) > width:
                output.append(current)
                current = token
            else:
                current += token
            assert font(size, bold).getlength(current) <= width, current
        output.append(current)
    assert ''.join(output) == value.replace('\n', '')
    return output


def text(parts, x, y, value, size=32, bold=False, color='#24374d'):
    """中文：输出SVG文字，并检查字号与画布宽度。"""
    actual_size = FONT_SIZES.get(size, size)
    assert actual_size >= MIN_SIZE
    assert x + font(size, bold).getlength(value) <= WIDTH - 24, value
    weight = 700 if bold else 400
    parts.append(
        f'<text x="{x}" y="{y}" font-size="{actual_size}" font-weight="{weight}" '
        f'fill="{color}">{escape(value)}</text>'
    )


def paragraph(parts, x, y, value, width, size=32, bold=False, color='#24374d'):
    """中文：绘制完整段落，返回下一行基线，供分区自动计算高度。"""
    for line in wrap(value, width, size, bold):
        text(parts, x, y, line, size, bold, color)
        y += FONT_SIZES.get(size, size) + 9
    return y


def card(parts, x, y, width, height, fill='#ffffff', stroke='#becddd'):
    """中文：绘制记录分区，规格文字与评分信息用不同底色区分。"""
    parts.append(
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
        f'rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    )


def section(parts, y, title, values, fill, stroke):
    """中文：自动排版整行记录区，完整保留长字段和逻辑解释。"""
    body = []
    cursor = paragraph(body, 54, y + 36, title, WIDTH - 108, 36, True) + 4
    for value in values:
        cursor = paragraph(body, 54, cursor, value, WIDTH - 108, 32) + 5
    height = cursor - y + 3
    card(parts, 32, y, WIDTH - 64, height, fill, stroke)
    parts.extend(body)
    return y + height


def device(parts, x, y, index, row, spec):
    """中文：展开一台设备的全部字段及所用规格的全部字段和完整description。"""
    body = []
    width = CARD_WIDTH - 44
    cursor = paragraph(body, x + 22, y + 36, f'B{index}｜{row["room"]}设备记录', width, 36, True) + 4
    values = [
        f'id（设备ID）={row["id"]}',
        f'room={row["room"]}；name={row["name"]}',
        f'state={json.dumps(row["state"], ensure_ascii=False, separators=(",", ":"))}',
        f'spec_id（所用规格）={row["spec_id"]}',
    ]
    for value in values:
        cursor = paragraph(body, x + 22, cursor, value, width, 30) + 4
    body.append(f'<path d="M{x+22} {cursor-8}H{x+CARD_WIDTH-22}" stroke="#c4d2df" stroke-width="2"/>')
    cursor += 26
    cursor = paragraph(body, x + 22, cursor, f'所查规格：{spec["id"]}', width, 34, True) + 4
    values = [
        f'id={spec["id"]}；family={spec["family"]}',
        f'action={spec["action"]}',
        f'low={spec["low"]}；high={spec["high"]}',
        f'token={spec["token"]}',
    ]
    for value in values:
        cursor = paragraph(body, x + 22, cursor, value, width, 30) + 4
    cursor += 8
    cursor = paragraph(body, x + 22, cursor, 'description（完整内容）', width, 32, True) + 4
    cursor = paragraph(body, x + 22, cursor, spec['description'], width, 30)
    height = cursor - y + 12
    return body, height


def main():
    """中文：从冻结数据生成v5宽版新图、PNG和配图说明，不触发训练或模型调用。"""
    case = next(
        row for row in json.loads((DATA / 'test.json').read_text(encoding='utf-8'))
        if row['id'] == 'test_light_max_00_1'
    )
    specs = {row['id']: row for row in json.loads((DATA / 'specs.json').read_text(encoding='utf-8'))}
    now = datetime.now(timezone(timedelta(hours=8)))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    stem = f'3_MiCU_例题记录与规格映射_v5_{now:%Y%m%d_%H%M%S}'
    svg = ROOT / (stem + '.svg')
    png = ROOT / (stem + '_preview.png')
    assert not svg.exists()
    parts = []
    text(parts, 32, 44, '⑥正式测试题：完整设备记录、规格与评分依据', 42, True)
    text(parts, 32, 84, '外围Python程序负责准备输入与评分；本阶段不更新模型参数。', 32)
    end = section(parts, 108, 'A｜从test.json读取测试题（材料⑥）', [
        f'id={case["id"]}；family={case["family"]}',
        f'command（用户指令）：{case["command"]}',
        f'phrase_template（出题句式）：{case["phrase_template"]}',
        'devices包含下方两台设备；出题标签和expected在D区单独保留。',
    ], '#eaf1ff', '#bdcde9')
    top = end + 20
    rendered = []
    for index, (x, row) in enumerate(zip((MARGIN, MARGIN + CARD_WIDTH + 24), case['devices']), 1):
        rendered.append((x, *device(parts, x, top, index, row, specs[row['spec_id']])))
    height = max(item[2] for item in rendered)
    for x, body, _ in rendered:
        card(parts, x, top, CARD_WIDTH, height)
        parts.extend(body)
    end = top + height
    left_center = MARGIN + CARD_WIDTH // 2
    right_center = WIDTH - left_center
    middle = WIDTH // 2
    parts.append(
        f'<path d="M{left_center} {end}V{end+18}H{middle}M{right_center} {end}V{end+18}H{middle}V{end+40}" '
        'fill="none" stroke="#6b819b" stroke-width="3" marker-end="url(#arrow)"/>'
    )
    end = section(parts, end + 46, 'C｜外围程序按spec_id查规格，再组装模型请求', [
        '两种输入都保留：command，以及每台设备的id、room、name、state。',
        'dev_624登记使用light_0：完整输入填该规格的description；压缩输入填<spec_token_1>。',
        'dev_905登记使用light_1：完整输入填该规格的description；压缩输入填<spec_token_7>。',
        '模型请求中的字段名为spec；内部spec_id不直接发送。设备ID不压缩，只有规格说明被替换。',
        '本图展示user材料的组装。system另行规定只输出device、action、value三个JSON字段及数值约束。',
    ], '#e7f4ed', '#a7cdb7')
    expected = json.dumps(case['expected'], ensure_ascii=False, separators=(',', ':'))
    end = section(parts, end + 20, 'D｜出题记录与独立预期：仅供程序保留，不发给模型', [
        f'target_room（目标房间）={case["target_room"]}；intent={case["intent"]}（最大值）。',
        'A区的phrase_template也只用于保留出题信息，不额外发送；客厅仍会出现在用户指令和设备房间里。',
        '预先确定答案：target_room=客厅→dev_905→spec_id=light_1→high=10；intent=max，因此目标值取10。',
        f'expected（题目独立预期，完整标准答案）：\n{expected}',
        'expected在出题时已经冻结。Qwen独立回答后，程序检查JSON与字段，再比较设备、动作、参数值及类型。',
        '评分结果不回传让模型重答。本例没有接入HA执行，因此该答案不表示灯的实际状态已经改变。',
    ], '#fff3df', '#dfc28f')
    footer = paragraph(parts, 32, end + 36, '电源契约：关机也允许设置目标亮度；设置数值不自动改变power。', WIDTH - 64, 30)
    height = footer + 12
    source = '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}">',
        '<title>MiCU正式测试题完整记录与规格映射</title>',
        '<desc>完整展示本题test.json的所有字段，以及light_0和light_1的全部规格字段和中文description。绿色为模型输入范围，黄色为评分材料。</desc>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#6b819b"/></marker></defs>',
        f'<rect width="{WIDTH}" height="{height}" fill="#f4f7fb"/>',
        '<g font-family="Microsoft YaHei, sans-serif">',
        *parts, '</g></svg>',
    ])
    xml = ET.fromstring(source)
    visible = ''.join(element.text or '' for element in xml.iter() if element.tag.endswith('text'))
    for row in case['devices']:
        spec = specs[row['spec_id']]
        assert spec['description'].replace('\n', '') in visible
    svg.write_text(source, encoding='utf-8')
    cairosvg.svg2png(url=str(svg), write_to=str(png))
    (ROOT / (stem + '.中文.md')).write_text(
        f'最后修改：{stamp}（Asia/Shanghai）\n\n# 3 MiCU完整例题配图说明\n\n'
        '本图读取正式测试题test_light_max_00_1与其引用的light_0、light_1。A区保留题号、类别、指令及句式；'
        'B区保留两台设备的全部字段和两份规格的全部字段，包括description完整原文；'
        'C区说明完整与压缩请求的组装；D区保留目标房间、意图、完整标准答案及评分职责。'
        '静态说明未概括删减，仅按实际字宽换行。按用户本次要求采用1600px宽画布、22～34px字号，收紧行距与分区间距。\n\n'
        f'![PNG预览]({png.name})\n', encoding='utf-8'
    )
    print(f'SVG={svg}')
    print(f'PNG={png}')
    print(f'画布={WIDTH}×{height}；完整description已逐字核对。')


if __name__ == '__main__':
    main()
