"""中文：从MiCU冻结结果绘制三张数据图，不重新训练、不调用模型、不修改实验记录。"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
from statistics import median

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import PercentFormatter
import numpy as np


ROOT = Path(__file__).resolve().parent
RESULT = ROOT.parents[2] / 'micu_token_demo' / 'outputs' / 'test_v1'
NOW = datetime.now(timezone(timedelta(hours=8)))
VERSION = NOW.strftime('%Y%m%d_%H%M%S')
STAMP = NOW.strftime('%Y-%m-%d %H:%M')
BACKGROUND = '#f6f8fc'
INK = '#22364b'
BLUE = '#4479bd'
GREEN = '#22866f'
PURPLE = '#8063b1'
ORANGE = '#ce9045'
RED = '#cf7774'


def read(name):
    """中文：读取已有正式结果，图表只取原始记录和汇总中的实测数值。"""
    return json.loads((RESULT / name).read_text(encoding='utf-8'))


def setup():
    """中文：注册中文字体，保留SVG中的文字，统一图表尺寸与颜色。"""
    font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
    plt.rcParams.update({
        'font.family': 'Microsoft YaHei', 'font.size': 13,
        'axes.titlesize': 16, 'axes.labelsize': 13,
        'xtick.labelsize': 12, 'ytick.labelsize': 13,
        'text.color': INK, 'axes.labelcolor': INK,
        'xtick.color': INK, 'ytick.color': INK,
        'figure.facecolor': BACKGROUND, 'axes.facecolor': BACKGROUND,
        'svg.fonttype': 'none', 'axes.unicode_minus': False,
        'savefig.dpi': 128,
    })


def tidy(axis, grid=True):
    """中文：去掉无关边框，让坐标轴保持从零开始且数字可比较。"""
    for side in ['top', 'right', 'left']:
        axis.spines[side].set_visible(False)
    axis.spines['bottom'].set_color('#bac7d5')
    axis.tick_params(axis='both', length=0, pad=9)
    if grid:
        axis.grid(axis='x', color='#dce3ed', linewidth=0.8)
        axis.set_axisbelow(True)


def export(figure, stem, explanation):
    """中文：输出带版本时间的SVG和PNG，并配套保存数据口径说明。"""
    name = f'3_MiCU_{stem}_v2_{VERSION}'
    svg = ROOT / (name + '.svg')
    png = ROOT / (name + '_preview.png')
    assert not svg.exists()
    figure.canvas.draw()
    renderer = figure.canvas.get_renderer()
    for label in figure.findobj(match=matplotlib.text.Text):
        if label.get_visible() and label.get_text():
            bounds = label.get_window_extent(renderer)
            assert bounds.x0 >= -1 and bounds.y0 >= -1, label.get_text()
            assert bounds.x1 <= figure.bbox.width + 1 and bounds.y1 <= figure.bbox.height + 1, label.get_text()
    figure.savefig(svg, facecolor=BACKGROUND)
    figure.savefig(png, facecolor=BACKGROUND)
    plt.close(figure)
    (ROOT / (name + '.中文.md')).write_text(
        f'最后修改：{STAMP}（Asia/Shanghai）\n\n# 3 MiCU：{stem}\n\n'
        f'{explanation}\n\n原始结果保存在micu_token_demo/outputs/test_v1。'
        '本图只读取已有记录，不重新运行实验。\n\n'
        f'![PNG预览]({png.name})\n', encoding='utf-8'
    )
    print(f'{stem}: {svg.name}')
    return {'svg': svg.name, 'png': png.name}


def overview(groups, swapped):
    """中文：比较六组通过率，交换组使用交换后独立预期评分。"""
    order = ['base_full', 'base_compressed', 'trained_full', 'trained_compressed', 'trained_masked', 'trained_swapped']
    labels = [
        '第1组  原模型／完整规格', '第2组  原模型／未训练token',
        '第3组  训练后／完整规格', '第4组  训练后／压缩token',
        '第5组  训练后／移除规格', '第6组  训练后／交换规格token',
    ]
    values = [groups[name]['passed'] for name in order]
    values[-1] = sum(row['swapped_evaluation']['passed'] for row in swapped)
    assert values == [48, 2, 128, 128, 94, 128]
    figure, axis = plt.subplots(figsize=(12.5, 6.8), dpi=128)
    figure.subplots_adjust(left=0.30, right=0.80, top=0.80, bottom=0.15)
    figure.suptitle('六组各答同一批128题：训练后完整与压缩输入均128/128', fontsize=22, fontweight='bold', x=0.035, ha='left', y=0.97)
    figure.text(0.035, 0.89, '前四组做基本对照；后两组为S10补充实验。第6组按交换后的规格重算独立预期。', fontsize=13)
    rates = np.array(values) / 128 * 100
    colors = ['#7891af', '#abb8c8', GREEN, GREEN, ORANGE, PURPLE]
    axis.barh(range(6), rates, height=0.58, color=colors)
    for index, (value, rate) in enumerate(zip(values, rates)):
        axis.text(rate + 2.0, index, f'{value}/128  ({rate:.2f}%)', va='center', fontsize=13, fontweight='bold')
    axis.set_yticks(range(6), labels)
    axis.invert_yaxis()
    axis.set_xlim(0, 100)
    axis.set_xticks([0, 25, 50, 75, 100])
    axis.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    axis.set_xlabel('按各组对应的题目独立预期评分：通过率')
    axis.axhline(3.5, color='#b8c4d3', linestyle='--', linewidth=1)
    tidy(axis)
    figure.text(0.035, 0.045, '原模型到训练后的提升包含三阶段训练的共同作用；本实验没有单独消融每个训练阶段。', fontsize=12)
    return export(figure, '结果图1_六组通过率', '六组同为128题。前五组按原题expected评分，第六组按swapped_expected评分；不使用其与原答案匹配56/128的数值冒充正确率。通过数依次48、2、128、128、94、128。')


def intervention(groups, swapped):
    """中文：展示移除规格损失及交换后正确回答的两类组成。"""
    changed = [row for row in swapped if row['answer_should_change']]
    unchanged = [row for row in swapped if not row['answer_should_change']]
    changed_correct = sum(row['swapped_evaluation']['passed'] for row in changed)
    unchanged_correct = sum(row['swapped_evaluation']['passed'] for row in unchanged)
    assert (len(changed), changed_correct, len(unchanged), unchanged_correct) == (72, 72, 56, 56)
    figure, axes = plt.subplots(1, 2, figsize=(12.5, 5.8), dpi=128)
    figure.subplots_adjust(left=0.12, right=0.96, top=0.73, bottom=0.30, wspace=0.40)
    figure.suptitle('两组补充实验：移除规格少通过34题；交换后答案跟随新规格', fontsize=21, fontweight='bold', x=0.035, ha='left', y=0.97)
    figure.text(0.035, 0.87, '全部使用同一个训练后模型，沿用同一批128题；改变规格信息后重新作答。', fontsize=13)
    left, right = axes
    for y, (name, count) in enumerate([('保留压缩规格', groups['trained_compressed']['passed']), ('移除规格', groups['trained_masked']['passed'])]):
        left.barh(y, count, color=GREEN, height=0.5, label='通过' if y == 0 else None)
        left.barh(y, 128 - count, left=count, color=RED, height=0.5, label='未通过' if y == 0 else None)
        left.text(count / 2, y, f'{count}题通过', va='center', ha='center', color='white', fontweight='bold', fontsize=13)
        if count < 128:
            left.text(count + (128-count)/2, y, f'{128-count}', va='center', ha='center', color='white', fontweight='bold')
    left.set_yticks([0, 1], ['保留压缩规格', '移除规格'])
    left.set_ylim(1.6, -0.65)
    left.set_title('第5组：规格信息被移除后', loc='left', pad=17, fontweight='bold')
    left.legend(loc='upper left', bbox_to_anchor=(0, -0.28), frameon=False, ncol=2, fontsize=12)
    right.barh([0], [changed_correct], height=0.5, color=BLUE, label='应变化，且跟随新规格答对')
    right.barh([0], [unchanged_correct], left=changed_correct, height=0.5, color=GREEN, label='应不变，且仍答对')
    right.text(changed_correct / 2, 0, '72题\n应变化，且改对', ha='center', va='center', color='white', fontweight='bold', fontsize=13)
    right.text(changed_correct + unchanged_correct / 2, 0, '56题\n应不变，且答对', ha='center', va='center', color='white', fontweight='bold', fontsize=12)
    right.set_yticks([])
    right.set_ylim(0.7, -0.7)
    right.set_title('第6组：按新规格评分128/128', loc='left', pad=17, fontweight='bold')
    right.legend(loc='upper left', bbox_to_anchor=(0, -0.28), frameon=False, fontsize=11)
    for axis in axes:
        axis.set_xlim(0, 128)
        axis.set_xticks([0, 32, 64, 96, 128])
        axis.set_xlabel('题数')
        tidy(axis)
    figure.text(0.035, 0.045, '交换组的原答案匹配56/128，只对应“不需要变化”的部分；它与按新规格评分128/128是不同口径。', fontsize=12)
    return export(figure, '结果图2_移除与交换规格', '左图按原预期比较保留压缩规格128/128与移除规格94/128；右图从交换组逐题记录统计，应改变参数的72题全部跟随正确，应不变的56题也全部正确。规格移除属于训练分布外输入，仅作辅助证据。')


def efficiency(groups, timing):
    """中文：区分128题的平均输入长度和16题实测延迟，保留全部计时样本点。"""
    full = [row for row in timing if row['mode'] == 'full']
    compressed = [row for row in timing if row['mode'] == 'compressed']
    assert len(full) == len(compressed) == 16
    left_ids = [row['id'] for row in full]
    indexed = {row['id']: row for row in compressed}
    compressed = [indexed[identity] for identity in left_ids]
    tokens = [groups['trained_full']['mean_input_tokens'], groups['trained_compressed']['mean_input_tokens']]
    prefill = [[row['prefill_ms_median'] for row in full], [row['prefill_ms_median'] for row in compressed]]
    generation = [[row['generation_ms'] / 1000 for row in full], [row['generation_ms'] / 1000 for row in compressed]]
    medians = [[median(v) for v in prefill], [median(v) for v in generation]]
    figure, axes = plt.subplots(1, 3, figsize=(12.5, 6.3), dpi=128)
    figure.subplots_adjust(left=0.07, right=0.98, top=0.73, bottom=0.22, wspace=0.38)
    figure.suptitle('输入减少56.05%；这次计时的延迟变化很小', fontsize=22, fontweight='bold', x=0.035, ha='left', y=0.97)
    figure.text(0.035, 0.87, '输入长度：正式128题平均值；计时：固定16题、同一模型、单请求、预热后交替测试。', fontsize=12.5)
    labels = ['完整规格', '压缩token']
    axes[0].bar([0, 1], tokens, color=[BLUE, GREEN], width=0.55)
    for x, value in enumerate(tokens):
        axes[0].text(x, value + 12, f'{value:.2f}', ha='center', va='bottom', fontsize=14, fontweight='bold')
    axes[0].set_ylim(0, 470)
    axes[0].set_ylabel('token')
    axes[0].set_title('平均输入长度\n−56.05%', fontweight='bold', pad=15)
    for axis, data, central, name, unit in [
        (axes[1], prefill, medians[0], 'Prefill中位数', '毫秒'),
        (axes[2], generation, medians[1], '完整生成中位数', '秒'),
    ]:
        for a, b in zip(*data):
            axis.plot([0, 1], [a, b], color='#cbd3df', linewidth=0.8, zorder=1)
        for x, values in enumerate(data):
            axis.scatter([x] * len(values), values, s=24, color=BLUE if x == 0 else GREEN, alpha=0.60, zorder=2)
            axis.hlines(central[x], x-0.16, x+0.16, color=INK, linewidth=3, zorder=3)
            axis.text(x, max(max(row) for row in data)*1.08, f'{central[x]:.2f}', ha='center', fontweight='bold', fontsize=14)
        delta = (central[1] / central[0] - 1) * 100
        axis.set_title(f'{name}\n{delta:+.2f}%', fontweight='bold', pad=15)
        axis.set_ylabel(unit)
        axis.set_ylim(0, max(max(row) for row in data) * 1.30)
    for axis in axes:
        axis.set_xticks([0, 1], labels)
        axis.set_xlim(-0.45, 1.45)
        tidy(axis, False)
        axis.grid(axis='y', color='#dce3ed', linewidth=0.8)
        axis.set_axisbelow(True)
    figure.text(0.035, 0.09, '计时图：每条连线对应同一道题，黑横线为中位数。Prefill先对每题3次测量取中位数，再汇总16题。', fontsize=12)
    figure.text(0.035, 0.04, '完整生成包含prefill与自回归生成；不含模型加载、tokenize或设备执行。本次未证明稳定的速度收益。', fontsize=12)
    return export(figure, '结果图3_输入长度与耗时', f'平均输入长度来自正式128题：{tokens[0]:.5f}与{tokens[1]:.5f} token。Prefill中位数为{medians[0][0]:.5f}与{medians[0][1]:.5f} ms，完整生成中位数为{medians[1][0]:.5f}与{medians[1][1]:.5f} s。每条计时连线对应同一道题，未合并独立题目为重复试验，也未推断显著性或真实部署速度。')


def main():
    """中文：核对六组题数与评分后生成三图，并保存配图清单。"""
    setup()
    groups = read('summary.json')['groups']
    swapped = read('trained_swapped.json')
    for name in ['base_full', 'base_compressed', 'trained_full', 'trained_compressed', 'trained_masked', 'trained_swapped']:
        assert groups[name]['total'] == 128
    figures = {
        'overview': overview(groups, swapped),
        'intervention': intervention(groups, swapped),
        'efficiency': efficiency(groups, read('latency.json')),
    }
    output = ROOT / '3_MiCU结果图清单.json'
    output.write_text(json.dumps(figures, ensure_ascii=False, indent=2), encoding='utf-8')
    output.with_suffix('.中文.md').write_text(
        f'最后修改：{STAMP}（Asia/Shanghai）\n\n# 3 MiCU结果图清单\n\n'
        'overview为六组通过率，intervention为规格移除与交换的结果，efficiency为输入长度及计时。'
        '各项包含SVG和PNG文件名，旧版本不覆盖。\n\n```json\n'
        + json.dumps(figures, ensure_ascii=False, indent=2) + '\n```\n', encoding='utf-8'
    )


if __name__ == '__main__':
    main()
