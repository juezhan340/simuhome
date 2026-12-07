"""中文：保留首次与第二次实例图的构图，使用统一术语生成新版本SVG和PNG。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import importlib.util
import re
import cairosvg

ASSETS = Path(__file__).resolve().parent


def main():
    """中文：只改图上步骤名与对应解释，原始输出、执行结果和旧版本均保留。"""
    spec = importlib.util.spec_from_file_location('adahome_instance_terms', ASSETS / '2_工作流统一术语.py')
    terms = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(terms)
    labels = terms.LABELS
    now = datetime.now(ZoneInfo('Asia/Shanghai'))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    date = now.strftime('%Y%m%d_%H%M%S')
    maps = {
        '2_电影指令首次处理_v1_20261129_2229': {
            '① 读取输入：命令行参数＋当前家庭': labels['input'],
            '② Qwen提取意图 → 宿主检索': labels['extract'],
            'SQLite没有历史反馈，继续分类。': labels['retrieve'] + '：未命中，进入③。',
            '③ Qwen分类：选择规划方式': labels['classify'],
            '④ Qwen一次生成草稿＋动作': labels['plan'],
            '⑤ 程序校验通过': labels['validate'],
            '⑥ preview先暂存，用户明确纠正': labels['confirm'],
            '⑦ 实际执行纠正后的动作': labels['execute'],
            '⑧ 执行成功后写入1条已确认偏好': labels['save'] + '：本次新增1条',
            '步骤①—⑧与合并文档第1章一一对应；下一次相同请求接步骤⑨。': '步骤①—⑧与02、2.1同名同号；下一次仍从①开始，再按②b是否命中分流。',
        },
        '2_电影指令下次处理_v1_20261129_2229': {
            '⑨ 第二次相同请求：命中已确认历史，跳过重新分类和规划': '第二次请求：复用同一流程，②b命中偏好历史后跳过③④',
            '读取当前家庭，Qwen再提取意图': labels['extract'],
            '宿主检索命中上一条已确认选择': labels['retrieve'],
            '相似度接近1；本例只有一条候选。': '命中1条：电视on概率1、灯on概率0。',
            '估计电视on概率1、客厅灯on概率0。': labels['predict'],
            '产生提议：电视on、客厅灯off，仍要校验并等待确认': labels['validate'] + '：电视on、客厅灯off',
            '没有重新调用分类器和规划器；这是历史已确认反馈的预测，不是模型重新写对了一份计划。': '②c形成动作提议；本轮跳过③④，进入⑤⑥。',
            '本次验收选择reject：不执行，不新增偏好记录': labels['confirm'] + '：本次reject，不进入⑦⑧',
        },
    }
    doc = ASSETS.parent / '2_AdaHome_从数据构建到执行评测的完整复现.md'
    content = doc.read_text('utf-8')
    for old, changes in maps.items():
        source = ASSETS / (old + '.svg')
        svg_text = source.read_text('utf-8')
        for before, after in changes.items():
            assert before in svg_text, before
            svg_text = svg_text.replace(before, escape(after))
        name = old.split('_v1_')[0] + '_v2_' + date
        svg, png = ASSETS / (name + '.svg'), ASSETS / (name + '_preview.png')
        if svg.exists() or png.exists():
            raise FileExistsError('拒绝覆盖已有图')
        svg.write_text(svg_text, encoding='utf-8')
        cairosvg.svg2png(url=str(svg), write_to=str(png), scale=2)
        svg.with_suffix('.中文.md').write_text(
            f'最后修改：{stamp}（Asia/Shanghai）\n\n# 实例图术语对齐\n\n'
            '保持原图构图及真实输入输出，仅按2_工作流统一术语.py统一名称。'
            '②a提取核心意图、②b检索偏好历史、②c加权预测设备状态与02、2.1共用含义；第二次请求不再新增⑨步骤。'
            '首次原提议仍只开灯，用户纠正后执行；第二次命中后拒绝，均不改实验记录。\n', encoding='utf-8')
        prefix = re.escape(old.split('_v1_')[0])
        content = re.sub(prefix + r'_v\d+_\d{8}_\d{6}_preview\.png', lambda _: png.name, content)
        content = re.sub(prefix + r'_v\d+_\d{8}_\d{6}\.svg', lambda _: svg.name, content)
        print(svg.name)
    content = re.sub(r'^最后修改：[^\n]*', '最后修改：' + stamp + '（Asia/Shanghai）', content, count=1)
    doc.write_text(content, encoding='utf-8')


if __name__ == '__main__':
    main()
