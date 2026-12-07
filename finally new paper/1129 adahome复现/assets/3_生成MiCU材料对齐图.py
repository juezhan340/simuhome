"""中文：按六类材料编号重画训练、答题与评分流程，流程使用S01—S10避免混号。"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import importlib.util
import json
import sys
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
DATA = PROJECT / 'micu_token_demo' / 'data'
RESULT = PROJECT / 'micu_token_demo' / 'outputs' / 'test_v1'
MODULE = importlib.util.spec_from_file_location('micu_wide_layout', ROOT / '3_生成MiCU完整例题图.py')
DRAW = importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(DRAW)
NOW = datetime.now(timezone(timedelta(hours=8)))
STAMP = NOW.strftime('%Y-%m-%d %H:%M')
VERSION = NOW.strftime('%Y%m%d_%H%M%S')


def read(path):
    """中文：只读冻结数据与正式结果，不重新生成题目或调用模型。"""
    return json.loads(path.read_text(encoding='utf-8'))


def compact(value):
    """中文：将真实标准答案和模型回答原样呈现为紧凑JSON。"""
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


def header(title, subtitle):
    """中文：统一使用1600像素宽画布与上图相同的小字号样式。"""
    parts = []
    DRAW.text(parts, 32, 44, title, 42, True)
    DRAW.text(parts, 32, 84, subtitle, 32)
    return parts


def arrow(parts, start, end):
    """中文：箭头只表示流程顺序，材料编号不作为步骤编号使用。"""
    middle = DRAW.WIDTH // 2
    parts.append(f'<path d="M{middle} {start}V{end}" fill="none" stroke="#6b819b" stroke-width="3" marker-end="url(#arrow)"/>')


def pair(parts, y, cards):
    """中文：并排展示两个训练阶段或两种输入条件，按较高卡片统一底边。"""
    rendered = []
    for x, (title, values, fill) in zip((32, 812), cards):
        body = []
        cursor = DRAW.paragraph(body, x + 22, y + 36, title, 712, 36, True) + 5
        for value in values:
            cursor = DRAW.paragraph(body, x + 22, cursor, value, 712, 30) + 5
        rendered.append((x, body, cursor - y + 4, fill))
    height = max(item[2] for item in rendered)
    for x, body, _, fill in rendered:
        DRAW.card(parts, x, y, 756, height, fill)
        parts.extend(body)
    return y + height


def finish(parts, end, stem, explanation):
    """中文：写入新版本SVG、同名PNG与中文说明，不覆盖已有配图。"""
    height = end + 24
    name = f'3_MiCU_{stem}_v3_{VERSION}'
    svg = ROOT / (name + '.svg')
    assert not svg.exists()
    source = '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{height}" viewBox="0 0 1600 {height}">',
        '<title>MiCU材料编号与执行流程对齐图</title>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#6b819b"/></marker></defs>',
        f'<rect width="1600" height="{height}" fill="#f4f7fb"/>',
        '<g font-family="Microsoft YaHei, sans-serif">', *parts, '</g></svg>',
    ])
    ET.fromstring(source)
    svg.write_text(source, encoding='utf-8')
    png = ROOT / (name + '_preview.png')
    DRAW.cairosvg.svg2png(url=str(svg), write_to=str(png))
    (ROOT / (name + '.中文.md')).write_text(
        f'最后修改：{STAMP}（Asia/Shanghai）\n\n# 3 MiCU：{stem}\n\n{explanation}\n\n'
        '材料①—⑥始终沿用正文0.2的数据编号，S01—S10仅表示流程步骤。图中文字读取既有冻结数据和正式结果，不改训练或评分。\n\n'
        f'![PNG预览]({png.name})\n', encoding='utf-8'
    )
    return {'svg': svg.name, 'png': png.name}


def main():
    """中文：从训练例题和测试例题各取真实记录，重画三个阶段并更新配图清单。"""
    train_rows = read(DATA / 'train.json')
    tests = read(DATA / 'test.json')
    train = next(row for row in train_rows if row['id'] == 'train_light_max_01_5')
    case = next(row for row in tests if row['id'] == 'test_light_max_00_1')
    full = next(row for row in read(RESULT / 'trained_full.json') if row['id'] == case['id'])
    compressed = next(row for row in read(RESULT / 'trained_compressed.json') if row['id'] == case['id'])
    base_full = next(row for row in read(RESULT / 'base_full.json') if row['id'] == case['id'])
    base_compressed = next(row for row in read(RESULT / 'base_compressed.json') if row['id'] == case['id'])
    swapped = next(row for row in read(RESULT / 'trained_swapped.json') if row['id'] == case['id'])
    groups = read(RESULT / 'summary.json')['groups']
    assert train['expected']['device'] == 'dev_639'
    assert full['generation']['text'] == compressed['generation']['text']
    figures = {}

    parts = header('训练：用材料①—④学习规格，再用材料⑤核对效果', '材料①—⑥对应0.2表格；S01—S10是流程步骤，二者分开编号。')
    end = DRAW.section(parts, 108, 'S01｜构建并冻结材料：①静态规格是共同依据', [
        '①静态规格8种：light_0亮度整数1～100→<spec_token_1>；light_1亮度整数1～10→<spec_token_7>。',
        '从①制作②双向映射训练对、③细粒度规格问答，并构建④训练、⑤验证、⑥正式测试问题。',
        'DeepSeek辅助中文表述与审阅；外围Python程序按规格与标记意图预先计算题目独立预期。',
    ], '#eaf1ff', '#bdcde9')
    arrow(parts, end, end + 30)
    end = pair(parts, end + 36, [
        ('S02｜读取材料②：双向映射训练', [
            '192条训练对，训练3轮；沿用0.2中的light_1例子。',
            '<spec_token_7> → light_1完整规格：brightness整数1～10，另支持power布尔开关。',
            'light_1完整规格 → <spec_token_7>。',
            '真实训练使用完整规格说明，这里只节选说明中的能力。',
        ], '#eeedfb'),
        ('S03｜读取材料③：细粒度规格问答', [
            '512条问答，训练3轮；在S02之后继续更新同一个模型。',
            '输入：设备规格<spec_token_7>，主要数值动作允许的最小值是多少？',
            '训练目标回答：1。与0.2材料③的例子一致。',
            '还学习动作名称、最大值、范围和power能力。',
        ], '#e7f4ed'),
    ])
    DRAW.text(parts, 32, end + 34, '更新顺序：S02双向映射 → S03规格问答 → S04指令任务训练。', 32, True)
    arrow(parts, end + 43, end + 68)
    end = DRAW.section(parts, end + 74, 'S04｜读取材料④：用真实训练题学会选择设备、动作和参数', [
        f'例题{train["id"]}：{train["command"]}。',
        '餐厅dev_639：power=false、brightness=2、登记light_1；书房dev_616：power=false、brightness=5、登记light_0。',
        f'两种输入分别填完整规格／对应token；同一训练目标均为{compact(train["expected"])}。',
        f'④的{len(train_rows)}题×两种输入＝1848条任务训练样本，训练2轮。',
        '本地Qwen3-0.6B更新LoRA r16与新增token向量，保存适配器、token向量和tokenizer。',
    ], '#eaf5fa', '#afc8dd')
    end = DRAW.section(parts, end + 20, '训练后检查：材料⑤与⑥各有用途', [
        '⑤验证问题64题：完整与压缩输入下分别核对，均64/64，不参与参数更新。',
        '⑥正式测试问题128题：留到S05—S10。0.3的客厅dev_905测试题不用于上面的三步训练。',
        '本次只验证规格token机制；未复现论文的课程学习、CoT强化学习、FP8或推测解码。',
    ], '#fff3df', '#dfc28f')
    if '--only-bench' in sys.argv:
        figures['training'] = read(ROOT / '3_MiCU配图清单.json')['training']
    else:
        figures['training'] = finish(parts, end, '规格token训练', 'S01构建材料①—⑥；S02、S03、S04依次使用材料②、③、④训练。训练例题沿用0.2的餐厅dev_639，而0.3的客厅dev_905属于材料⑥正式测试。')

    parts = header('前四组作答：原模型／训练后模型 × 完整规格／规格token', '四组各答同一批128题，共512次；S05读题→S06组装输入→S07生成回答，是一次作答的三个步骤。')
    end = DRAW.section(parts, 108, 'S05｜外围Python程序读取⑥正式测试问题及①静态规格', [
        f'用户指令：{case["command"]}。',
        f'整批共有128题；图中只展开同一道例题{case["id"]}。',
        '书房dev_624，阅读灯，power=true、brightness=1，spec_id=light_0。',
        '客厅dev_905，阅读灯，power=false、brightness=6，spec_id=light_1。',
        '由spec_id查材料①；编号light_0/light_1仅在程序内部使用。模型不接收本题expected、intent、target_room或phrase_template。',
    ], '#eaf1ff', '#bdcde9')
    arrow(parts, end, end + 30)
    end = pair(parts, end + 36, [
        ('S06｜完整输入：spec填完整规格说明', [
            'dev_624 → light_0的description：brightness整数1～100，支持power开关。',
            'dev_905 → light_1的description：brightness整数1～10，支持power开关。',
            '与0.3的B1／B2记录一致；此处节选，实际发送完整description。',
        ], '#fff3e8'),
        ('S06｜压缩输入：spec只填特殊token', [
            'dev_624 → light_0 → <spec_token_1>。',
            'dev_905 → light_1 → <spec_token_7>。',
            'spec字段仅填对应token，不附内部spec_id、规格解释或标准答案。',
        ], '#e7f4ed'),
    ])
    DRAW.text(parts, 32, end + 34, '这两种输入分别交给原模型、训练后模型，形成四组；设备身份、状态及输出约束保持一致。', 32)
    arrow(parts, end + 43, end + 68)
    end = DRAW.section(parts, end + 74, 'S07｜每组生成128条回答：下面是同一道例题的四组实际输出', [
        f'原模型／完整规格：{base_full["generation"]["text"]}',
        f'原模型／未训练token：{base_compressed["generation"]["text"]}',
        f'训练后／完整规格：{full["generation"]["text"]}',
        f'训练后／压缩token：{compressed["generation"]["text"]}',
        '本阶段只生成并保存回答，不更新权重；标准答案由下一章的S08—S09读取和比较。',
    ], '#eaf5fa', '#afc8dd')
    figures['inference'] = finish(parts, end, '同题完整与压缩输入', '前四组为原模型／训练后模型与完整规格／规格token的组合，各答同一批128题。S05—S07是同一次作答内部的三个步骤，合计512次作答。图中展示一题的四组真实输出，设备与规格沿用0.3记录。')

    parts = header('核对前四组答案，再加移除／交换两组：共六组×128题', 'S08读取独立预期→S09比较回答；S10另加两组重新作答并评分，六组共768次作答。')
    end = pair(parts, 108, [
        ('S08｜读取⑥测试题保存的expected', [
            f'本题：{case["id"]}。',
            f'题目独立预期expected：\n{compact(case["expected"])}',
            '来源：target_room=客厅→dev_905→light_1上限10；intent=max。',
            'expected在S01出题时已冻结，只供评分。',
        ], '#eaf1ff'),
        ('S07结果｜读取模型实际生成的回答', [
            '前四组各保存128条回答，本例四组的brightness参数如下：',
            '原模型／完整：dev_624、100；原模型／token：dev_905、6。',
            '训练后／完整：dev_905、10；训练后／token：dev_905、10。',
            '完整JSON见上一图S07；本次没有HA设备执行或状态回读。',
        ], '#e7f4ed'),
    ])
    arrow(parts, end, end + 30)
    end = DRAW.section(parts, end + 36, 'S09｜外围Python程序严格比较：格式、字段、参数类型和值', [
        '先检查JSON与device、action、value字段，再与expected逐项比较：dev_905、brightness、整数10。',
        '前四组通过数依次为48/128、2/128、128/128、128/128，分组顺序同上一图S07。',
        '每题每组只答一次，不将正确答案反馈模型修正；⑤验证材料不混入这128题。',
    ], '#eaf5fa', '#afc8dd')
    arrow(parts, end, end + 30)
    end = DRAW.section(parts, end + 36, 'S10｜另加第5、6组：训练后模型各重新回答同一批128题', [
        f'第5组移除规格：拿掉规格信息，生成新回答，仍与原题独立预期比较；通过{groups["trained_masked"]["passed"]}/128。',
        '第6组交换规格token：同一需求、设备ID与当前状态不变，交换同类规格token；标准答案随新规格重算。',
        '本例客厅dev_905从<spec_token_7>改用<spec_token_1>，相当于使用light_0能力，亮度上限从10变为100。',
        f'交换后独立预期：{compact(swapped["swapped_expected"])}；实际输出：{swapped["generation"]["text"]}。',
        f'第6组按新预期通过{groups["trained_swapped"]["counterfactual_passed"]}/128；72题应改变参数，72题全部跟随正确。与原答案仍匹配56/128。',
        '前四组512次＋新增两组256次＝六组768次；所有组都使用材料⑥的同一批128题。',
    ], '#eeedfb', '#c7c1df')
    figures['evaluation'] = finish(parts, end, '独立预期与token干预评测', 'S08—S09比较前四组回答与独立预期；S10另增加移除规格、交换规格token两组，每组重新回答同一批128题。六组共768次作答。交换组按新规格重算预期，不能按原答案匹配数56/128判作只答对56题。')

    index = ROOT / '3_MiCU配图清单.json'
    index.write_text(json.dumps(figures, ensure_ascii=False, indent=2), encoding='utf-8')
    index.with_suffix('.中文.md').write_text(
        f'最后修改：{STAMP}（Asia/Shanghai）\n\n# 3 MiCU配图清单\n\n'
        '当前图由3_生成MiCU材料对齐图.py生成。材料编号沿用0.2的①—⑥，流程步骤采用S01—S10。'
        'training讲S01—S04与验证，inference讲S05—S07，evaluation讲S08—S10并读取S07回答。'
        '正文引用本轮SVG，同时保留同名PNG预览；旧版保留。\n\n```json\n'
        + json.dumps(figures, ensure_ascii=False, indent=2) + '\n```\n', encoding='utf-8'
    )
    print(json.dumps(figures, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
