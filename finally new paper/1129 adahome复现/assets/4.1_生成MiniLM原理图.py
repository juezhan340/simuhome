"""中文：把MiniLM来源、共享编码器训练和推理网络画成论文式架构图。"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import importlib.util
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
MODULE = importlib.util.spec_from_file_location('minilm_arch_layout', ROOT / '3_生成MiCU完整例题图.py')
DRAW = importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(DRAW)


def label(parts, x, y, value, size=24, bold=False, color='#24374d'):
    """中文：绘制单行标签，复用字体测量检查画布边界。"""
    DRAW.text(parts, x, y, value, size, bold, color)


def centered(parts, x, y, width, values, size=24, bold=False, color='#24374d'):
    """中文：将多行短标签居中，不把解释段落塞进网络模块。"""
    for i, value in enumerate(values):
        measured = DRAW.font(size, bold).getlength(value)
        assert measured <= width-12, value
        label(parts, x+(width-measured)/2, y+i*(size+8), value, size, bold, color)


def box(parts, x, y, width, height, values, fill='#ffffff', stroke='#aebed0', size=24):
    """中文：绘制承载算法或张量名称的模块。"""
    DRAW.card(parts, x, y, width, height, fill, stroke)
    first = y+(height-(len(values)-1)*(size+8))/2+size*.35
    centered(parts, x, first, width, values, size)


def flow(parts, path, gradient=False, marker=True):
    """中文：实线表示前向或来源，橙色虚线表示训练更新，支持折线避让。"""
    color = '#c17435' if gradient else '#627c96'
    dash = ' stroke-dasharray="7 5"' if gradient else ''
    head = f' marker-end="url(#{"grad" if gradient else "arrow"})"' if marker else ''
    parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.5"{dash}{head}/>')


def matrix(parts, x, y, rows, columns, cell=15, diagonal=False):
    """中文：绘制形状示意矩阵，色块不冒充实际注意力或向量数值。"""
    for row in range(rows):
        for column in range(columns):
            strong = (row == column) if diagonal else ((row*3+column*5)%7 < 2)
            color = '#627cb2' if strong else '#e2e8f5'
            parts.append(f'<rect x="{x+column*cell}" y="{y+row*cell}" width="{cell-2}" height="{cell-2}" rx="2" fill="{color}"/>')


def stack(parts, x, y, width, height, values, teacher=False):
    """中文：用叠层轮廓表示多层编码器，避免把网络画成段落卡片。"""
    fill = '#e3ebfa' if teacher else '#eee7fa'
    for shift in [12, 6]:
        DRAW.card(parts, x+shift, y-shift, width, height, '#f8f9fc', '#c9cddd')
    box(parts, x, y, width, height, values, fill, '#9cadd0')


def main():
    """中文：生成蒸馏、对比训练、推理网络三个子图，并保存新版本SVG及PNG。"""
    now = datetime.now(timezone(timedelta(hours=8)))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    stem = f'4.1_MiniLM原理_训练来源与句子编码_v2_{now:%Y%m%d_%H%M%S}'
    parts = []
    label(parts, 32, 44, 'MiniLM：从注意力蒸馏到句向量编码', 42, True)
    label(parts, 32, 84, '训练时更新编码器参数；使用时加载固定权重。下方展开一次句子编码的内部结构。')

    # 中文：左上子图将教师、学生、关系矩阵和蒸馏损失分开绘制。
    DRAW.card(parts, 32, 108, 600, 542, '#fafbff', '#becde2')
    label(parts, 54, 146, 'A① 底座来源：注意力蒸馏', 28, True)
    box(parts, 172, 174, 320, 48, ['同一批文本'], '#ffffff')
    flow(parts, 'M332 222V238H170V264')
    flow(parts, 'M332 238H478V264')
    stack(parts, 62, 270, 212, 96, ['教师 UniLMv2', 'BERT-Base规模'], True)
    stack(parts, 370, 270, 224, 96, ['学生 MiniLM', '12层 / 384维'])
    flow(parts, 'M168 366V404')
    flow(parts, 'M482 366V404')
    matrix(parts, 94, 408, 4, 4)
    matrix(parts, 166, 408, 4, 4)
    matrix(parts, 408, 408, 4, 4)
    matrix(parts, 480, 408, 4, 4)
    centered(parts, 74, 495, 180, ['教师 QK / VV'], 22)
    centered(parts, 384, 495, 180, ['学生 QK / VV'], 22)
    flow(parts, 'M168 503V518H326V530')
    flow(parts, 'M482 503V518H326V530')
    box(parts, 204, 534, 244, 46, ['KL蒸馏损失'], '#fff1de', '#d9b98f')
    flow(parts, 'M448 557H612V318H596', True)
    label(parts, 478, 529, '更新学生', 22, False, '#a5622c')
    label(parts, 58, 626, '12层学生 → 隔层保留 → 6层初始化', 24, True)
    flow(parts, 'M632 612H660')

    # 中文：右上子图使用共享参数双塔、批次相似度矩阵及损失表现句向量微调。
    DRAW.card(parts, 660, 108, 908, 542, '#fafbff', '#becde2')
    label(parts, 682, 146, 'A② 句向量训练：共享编码器的对比学习', 28, True)
    label(parts, 684, 184, '加载A①的6层初始化；正配对与同批其他候选参与比较。', 24)
    box(parts, 684, 210, 344, 68, ['锚句批次 A', 'I forgot my password.'], size=22)
    box(parts, 1194, 210, 346, 68, ['配对批次 B', 'How can I reset my password?'], size=22)
    flow(parts, 'M856 278V314')
    flow(parts, 'M1367 278V314')
    stack(parts, 728, 320, 264, 86, ['MiniLM θ', '池化＋归一化'])
    stack(parts, 1236, 320, 264, 86, ['MiniLM θ', '池化＋归一化'])
    parts.append('<path d="M1006 358H1234" fill="none" stroke="#9c83ba" stroke-width="2.5" stroke-dasharray="7 5"/>')
    centered(parts, 1004, 344, 222, ['共享参数 θ'], 22)
    flow(parts, 'M860 406V420')
    flow(parts, 'M1368 406V420')
    matrix(parts, 796, 424, 3, 9, 14)
    matrix(parts, 1304, 424, 3, 9, 14)
    label(parts, 700, 454, '批次 U', 22)
    label(parts, 1208, 454, '批次 V', 22)
    flow(parts, 'M860 466V508H1052')
    flow(parts, 'M1368 466V472H1100V478')
    matrix(parts, 1058, 480, 3, 3, 32, True)
    centered(parts, 1008, 602, 200, ['相似度矩阵'], 22)
    flow(parts, 'M1153 526H1220')
    box(parts, 1226, 504, 288, 60, ['交叉熵对比损失'], '#fff1de', '#d9b98f')
    flow(parts, 'M1514 534H1544V364H1502', True)
    label(parts, 1452, 458, '更新θ', 22, False, '#a5622c')
    label(parts, 686, 630, '发布权重：all-MiniLM-L6-v2', 26, True)
    label(parts, 1158, 630, '训练池：超过10亿句对', 24)
    flow(parts, 'M920 650V678')

    # 中文：底部展开推理路径，池化与归一化不画成另一个LLM。
    DRAW.card(parts, 32, 678, 1536, 578, '#fbfdfc', '#b5cfbf')
    label(parts, 54, 720, 'B 使用阶段：一次encode()怎样得到384维句向量', 28, True)
    label(parts, 54, 756, '例句：How can I reset my password?　　6层编码器，隐藏宽度384，约2271万参数。', 24)
    centered(parts, 54, 810, 236, ['B① 分词'], 24, True)
    box(parts, 54, 870, 236, 190, ['[CLS] how can', 'i reset my', 'password ? [SEP]', '共9个token'], '#f4f7fc')
    flow(parts, 'M290 964H342')
    centered(parts, 348, 810, 214, ['嵌入表示'], 24, True)
    matrix(parts, 374, 876, 9, 8, 20)
    centered(parts, 346, 1100, 220, ['9 × 384', '词＋位置＋句段'], 22)
    flow(parts, 'M548 964H594V869H638')
    centered(parts, 614, 810, 356, ['B② Transformer ×6'], 24, True)
    DRAW.card(parts, 614, 832, 356, 310, '#f4effb', '#b5a6cb')
    box(parts, 638, 842, 308, 54, ['多头自注意力'], '#e7def6', '#b5a6cb')
    flow(parts, 'M792 896V914')
    box(parts, 638, 918, 308, 40, ['残差相加＋LayerNorm'], '#ffffff', '#b5a6cb', 22)
    flow(parts, 'M792 958V978')
    box(parts, 638, 982, 308, 54, ['前馈网络 FFN'], '#e7def6', '#b5a6cb')
    flow(parts, 'M792 1036V1054')
    box(parts, 638, 1058, 308, 40, ['残差相加＋LayerNorm'], '#ffffff', '#b5a6cb', 22)
    flow(parts, 'M626 869V938H638')
    flow(parts, 'M792 958V970H958V1078H946')
    centered(parts, 636, 1128, 308, ['每层：12个注意力头'], 22)
    flow(parts, 'M792 1098V1160H990V962H1020')
    label(parts, 985, 1186, 'H：9 × 384', 22)
    centered(parts, 1012, 810, 194, ['B③ 句向量汇聚'], 24, True)
    box(parts, 1022, 906, 180, 112, ['平均池化', '忽略PAD'], '#e5f3ea', '#a5c6af')
    flow(parts, 'M1202 962H1252')
    box(parts, 1256, 906, 136, 112, ['L2', '归一化'], '#e5f3ea', '#a5c6af')
    flow(parts, 'M1392 962H1448')
    matrix(parts, 1454, 902, 7, 1, 18)
    centered(parts, 1414, 1062, 128, ['句向量', '384维'], 22)
    label(parts, 1022, 1104, '有效位置平均 → 长度归一化', 22)
    label(parts, 54, 1230, '矩阵色块是结构示意；9个token、9×384输出与参数量已在本机核对。橙色虚线表示训练更新。', 22)

    height = 1280
    source = '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{height}" viewBox="0 0 1600 {height}">',
        '<title>MiniLM论文式架构图：蒸馏、共享编码器训练与推理网络</title>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#627c96"/></marker><marker id="grad" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#c17435"/></marker></defs>',
        f'<rect width="1600" height="{height}" fill="#ffffff"/>',
        '<g font-family="Microsoft YaHei, sans-serif">', *parts, '</g></svg>',
    ])
    ET.fromstring(source)
    svg, png = ROOT/(stem+'.svg'), ROOT/(stem+'_preview.png')
    assert not svg.exists()
    svg.write_text(source, encoding='utf-8')
    DRAW.cairosvg.svg2png(url=str(svg), write_to=str(png))
    (ROOT/(stem+'.中文.md')).write_text(
        f'最后修改：{stamp}（Asia/Shanghai）\n\n# 4.1 MiniLM论文式架构图\n\n'
        'A①展开教师与学生、QK/VV关系及蒸馏损失；A②展开共享编码器、批次相似度矩阵和对比损失；'
        'B展开分词、嵌入张量、六层Transformer、平均池化、归一化和384维输出。'
        '实线为前向或来源连接，橙色虚线为训练参数更新；矩阵色块为结构示意，不表示实测权重或分数。'
        '底座来源、参数量和形状沿用正文已核对依据，没有新训练或新实验。\n\n'
        f'![PNG预览]({png.name})\n', encoding='utf-8'
    )
    print(svg.name)
    print(png.name)


if __name__ == '__main__':
    main()
