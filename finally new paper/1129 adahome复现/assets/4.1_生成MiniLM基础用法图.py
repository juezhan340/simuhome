"""中文：把已完成的三条FAQ语义匹配演示画成基础流程图，不重新调用模型。"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import importlib.util
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
MODULE = importlib.util.spec_from_file_location('minilm_basic_layout', ROOT / '3_生成MiCU完整例题图.py')
DRAW = importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(DRAW)


def arrow(parts, start, end):
    """中文：连接固定程序步骤，说明最小演示没有Agent选择工具的循环。"""
    parts.append(f'<path d="M800 {start}V{end}" fill="none" stroke="#6b819b" stroke-width="3" marker-end="url(#arrow)"/>')


def main():
    """中文：绘制FAQ输入、向量编码、比较排序和返回原文，并保存SVG及PNG预览。"""
    now = datetime.now(timezone(timedelta(hours=8)))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    stem = f'4.1_MiniLM基础用法_FAQ相似匹配_v1_{now:%Y%m%d_%H%M%S}'
    parts = []
    DRAW.text(parts, 32, 44, 'MiniLM最小用法：输入文字 → 编码成向量 → 找相近文字', 42, True)
    DRAW.text(parts, 32, 84, '本机真实运行：一个现成模型、三条FAQ、一个新问题；整个演示用Python完成。', 32)
    end = DRAW.section(parts, 108, '① 程序准备三条候选问题，以及一个新问题', [
        'FAQ 1：How can I reset my password?（怎样重置密码？）',
        'FAQ 2：How do I change the delivery address?（怎样修改收货地址？）',
        'FAQ 3：What will the weather be tomorrow?（明天天气怎样？）',
        '新问题：I forgot my password. How can I get back into my account?（忘记密码，怎样重新进入账户？）',
    ], '#eaf1ff', '#bdcde9')
    arrow(parts, end, end+30)
    end = DRAW.section(parts, end+36, '② 加载现成MiniLM，用同一个模型分别编码', [
        'model.encode(三条FAQ) → 三个384维向量，形状(3, 384)。',
        'model.encode(新问题) → 一个384维向量，形状(384,)。',
        '模型负责把文字转换成数字表示；本步骤不写答案、不选工具、不训练模型。',
    ], '#eaf5fa', '#afc8dd')
    arrow(parts, end, end+30)
    end = DRAW.section(parts, end+36, '③ Python比较查询向量与三个候选向量，按相似度排序', [
        '向量已归一化，scores = vectors @ query_vector，即三个余弦相似度。',
        '本机实测：重置密码0.820915；修改地址0.125428；天气0.029463。',
        '比较与排序由普通数值运算完成；相似度不是正确概率，也不是MiniLM生成的自然语言回答。',
    ], '#e7f4ed', '#a7cdb7')
    arrow(parts, end, end+30)
    end = DRAW.section(parts, end+36, '④ 返回最相近的原文：“How can I reset my password?”', [
        '客服系统：据此找到这条FAQ已有的答案，再返回给用户；本演示只返回匹配问题。',
        '文本去重：把新文本与已有文本比较，再按验证过的阈值判断；知识库检索：返回相近段落。',
        '完整演示到这里已经成立；后面是否接LLM、数据库或Agent，由上层工程决定。',
    ], '#fff3df', '#dfc28f')
    height = end+24
    source = '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{height}" viewBox="0 0 1600 {height}">',
        '<title>MiniLM最小FAQ语义匹配：本机实测三条候选</title>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#6b819b"/></marker></defs>',
        f'<rect width="1600" height="{height}" fill="#f4f7fb"/>',
        '<g font-family="Microsoft YaHei, sans-serif">', *parts, '</g></svg>',
    ])
    ET.fromstring(source)
    svg, png = ROOT/(stem+'.svg'), ROOT/(stem+'_preview.png')
    assert not svg.exists()
    svg.write_text(source, encoding='utf-8')
    DRAW.cairosvg.svg2png(url=str(svg), write_to=str(png))
    (ROOT/(stem+'.中文.md')).write_text(
        f'最后修改：{stamp}（Asia/Shanghai）\n\n# 4.1 MiniLM基础用法配图\n\n'
        '本图对应第2章：三条FAQ与新问题使用同一个MiniLM编码，再用Python算余弦相似度，返回原文。'
        '分数来自本机4.1_MiniLM基础用法.py实际运行，保留六位小数；无LLM、数据库或Agent调用。'
        '本图①—④只表示基础示例步骤，与第3章示意图和SAGE模块编号分开。\n\n'
        f'![PNG预览]({png.name})\n', encoding='utf-8'
    )
    print(svg.name)
    print(png.name)


if __name__ == '__main__':
    main()
