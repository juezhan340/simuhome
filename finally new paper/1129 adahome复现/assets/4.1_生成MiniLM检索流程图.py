"""中文：生成MiniLM语义检索的教学流程图及PNG，不运行模型或改变SAGE实验。"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import importlib.util
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
MODULE = importlib.util.spec_from_file_location('minilm_layout', ROOT / '3_生成MiCU完整例题图.py')
DRAW = importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(DRAW)


def step(parts, y, title, values, offline=False):
    """中文：以编号串起准备与查询两个阶段，箭头表示固定程序流程。"""
    fill, stroke = ('#eaf1ff', '#bdcde9') if offline else ('#e7f4ed', '#a7cdb7')
    return DRAW.section(parts, y, title, values, fill, stroke)


def arrow(parts, start, end):
    """中文：连接同一请求的前后步骤，不表示LLM自主选择工具。"""
    parts.append(f'<path d="M800 {start}V{end}" fill="none" stroke="#6b819b" stroke-width="3" marker-end="url(#arrow)"/>')


def main():
    """中文：输出带版本时间的SVG、同名PNG与说明，并打印文件名供正文引用。"""
    now = datetime.now(timezone(timedelta(hours=8)))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    stem = f'4.1_MiniLM_从历史索引到偏好回答_v2_{now:%Y%m%d_%H%M%S}'
    parts = []
    DRAW.text(parts, 32, 44, 'MiniLM找相关历史，LLM依据历史解释偏好', 42, True)
    DRAW.text(parts, 32, 84, '教学例子：询问Abhisek的客厅灯光偏好；示意记录与召回，无实测分数。', 32)
    end = step(parts, 108, '① 准备阶段｜把原文和归属信息保存下来', [
        'r01：Dim the lights in the living room.（把客厅灯调暗）',
        'r02：I prefer warm light in the living room.（我喜欢客厅暖光）；r03是足球偏好记录。',
        '每条同时保存记录ID、用户、日期等信息；用户档案可单独保存，供第⑤步读取。',
    ], True)
    arrow(parts, end, end + 30)
    end = step(parts, end + 36, '② 准备阶段｜同一个MiniLM编码历史，程序建立向量索引', [
        '每条原文 → all-MiniLM-L6-v2 → 一个384维向量；索引关联向量、原文及记录ID。',
        '按用户隔离或先做用户过滤；新增历史可增量编码入库。本步骤使用现成权重，不训练模型。',
    ], True)
    arrow(parts, end, end + 30)
    end = step(parts, end + 36, '③ 查询阶段｜当前问题也用同一模型编码', [
        '查询：What lighting does Abhisek prefer in the living room?（Abhisek喜欢什么客厅灯光？）',
        'MiniLM把整句查询编码成384维向量；无需先让LLM写答案，也无需逐个关键词分别检索。',
    ])
    arrow(parts, end, end + 30)
    end = step(parts, end + 36, '④ 查询阶段｜程序比较向量，取回相关原文', [
        '只在Abhisek的索引中比较；本图按余弦相似度举例，取前k条，返回原文和记录ID。',
        '教学示意取k=2，召回r01、r02；SAGE源码默认k=5。这里未实际计算排序或相似度分数。',
    ])
    arrow(parts, end, end + 30)
    end = step(parts, end + 36, '⑤ 查询阶段｜程序拼提示，LLM读取文字证据', [
        '当前问题＋召回的r01、r02原文＋用户档案＋回答要求 → 调一次LLM。',
        'LLM看到的是文本证据；384维向量留在检索侧，不作为提示中的一串数字发送。',
    ])
    arrow(parts, end, end + 30)
    end = step(parts, end + 36, '⑥ 返回阶段｜输出偏好解释，交回调用方', [
        '合理回答示意：历史表明Abhisek偏好客厅较暗、偏暖的灯光；记录未给出固定亮度数值。',
        '在SAGE中，这份解释返回SAGE主Agent，再由主Agent决定后续动作；本流程本身没有控制设备。',
    ])
    height = end + 24
    source = '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{height}" viewBox="0 0 1600 {height}">',
        '<title>MiniLM语义检索与LLM偏好解释：准备和查询六步</title>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#6b819b"/></marker></defs>',
        f'<rect width="1600" height="{height}" fill="#f4f7fb"/>',
        '<g font-family="Microsoft YaHei, sans-serif">', *parts, '</g></svg>',
    ])
    ET.fromstring(source)
    svg, png = ROOT / (stem + '.svg'), ROOT / (stem + '_preview.png')
    assert not svg.exists()
    svg.write_text(source, encoding='utf-8')
    DRAW.cairosvg.svg2png(url=str(svg), write_to=str(png))
    (ROOT / (stem + '.中文.md')).write_text(
        f'最后修改：{stamp}（Asia/Shanghai）\n\n# 4.1 MiniLM检索流程配图\n\n'
        '①②说明历史准备与向量索引；③④说明查询编码与相似检索；⑤⑥说明文本拼接、LLM解释及返回。'
        '编号只属于本教学图，不替代SAGE总架构编号。例子是教学示意，未运行MiniLM或LLM，未生成真实分数。\n\n'
        f'![PNG预览]({png.name})\n', encoding='utf-8'
    )
    print(svg.name)
    print(png.name)


if __name__ == '__main__':
    main()
