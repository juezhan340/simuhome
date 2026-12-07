"""中文：依据AdaHome原论文§3.2绘制语义检索与偏好预测图，不调用模型或修改实验。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import importlib.util
import re
import cairosvg

ASSETS = Path(__file__).resolve().parent


def main():
    """中文：复用大字卡片样式，新建SVG与PNG；已有图位只刷新引用，保留完整提示词。"""
    spec = importlib.util.spec_from_file_location('adahome_flow_style', ASSETS / '2_生成AdaHome编排与上下文图.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    node, arrow, label = module.node, module.arrow, module.label
    labels = module.LABELS
    now = datetime.now(ZoneInfo('Asia/Shanghai'))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    name = '2.1_AdaHome_论文语义检索与偏好预测_v2_' + now.strftime('%Y%m%d_%H%M%S')
    svg = ASSETS / (name + '.svg')
    png = ASSETS / (name + '_preview.png')
    if svg.exists() or png.exists():
        raise FileExistsError('拒绝覆盖旧图版本')
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1270" viewBox="0 0 1440 1270">',
        '<title>AdaHome原论文：整个意图编码、相似历史检索、加权预测与反馈更新</title>',
        '<style>text{font-family:"Microsoft YaHei",sans-serif;fill:#20364c}.title{font-size:40px;font-weight:700}.head{font-size:34px;font-weight:700}.body{font-size:30px}.note{font-size:29px;fill:#526982}</style>',
        '<defs><marker id="normal" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#8195ab"/></marker><marker id="green" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#50907b"/></marker></defs>',
        '<rect width="1440" height="1270" fill="#f5f7fb"/>',
    ]
    label(parts, 35, 52, 'AdaHome原论文：语义检索历史，再加权预测设备偏好', 'title')
    label(parts, 35, 97, '依据§3.2、图3与附录C；下列短语是原理示意，未冒充本次模型输出。', 'note')
    node(parts, 35, 130, 650, 215, labels['extract'], [
        '例如提取出movie night。',
        '整个短语 → 一个句子向量v_new。',
        '近义短语也按语义相似度匹配。',
    ], '#eeeefa')
    node(parts, 755, 130, 650, 215, '偏好历史：已确认的交互记录', [
        '向量库：历史意图向量v_i。',
        '关系库：设备状态x_i＋时间t_i。',
        '历史动作来自用户确认或纠正。',
    ], '#edf6f1')
    arrow(parts, 'M360 345V370H720V402')
    arrow(parts, 'M1080 345V370H720V402')
    node(parts, 35, 415, 1370, 170, labels['retrieve'] + '：FAISS取top-10，再按余弦阈值过滤', [
        '用v_new比较历史v_i，保留相关交互，并关联取回设备状态与时间。',
        '比的是完整意图的向量；movie与night不拆开各查一次，也不要求文字完全相同。',
    ], '#eaf1fb')
    arrow(parts, 'M300 585V647')
    arrow(parts, 'M1020 585V647')
    label(parts, 330, 628, '没有合适历史', 'note')
    label(parts, 1050, 628, '有合适历史', 'note')
    node(parts, 35, 660, 535, 220, '未命中：进入③④', [
        labels['classify'],
        labels['plan'],
        '历史不匹配时仍有回退路径。',
    ], '#fff3e7')
    node(parts, 635, 660, 770, 220, labels['predict'], [
        'w_i＝相似度³ × exp(−0.1 × 间隔天数)。',
        '每个设备：P(on)＝Σ(w_i × x_i)／Σw_i。',
        '得到各设备的开／关偏好预测。',
    ], '#edf6f1')
    arrow(parts, 'M300 880V910H720V942')
    arrow(parts, 'M1020 880V910H720V942')
    node(parts, 35, 955, 1370, 170, labels['save'] + '：⑥确认／纠正并⑦执行后写入', [
        '保存新意图向量、最终设备状态与时间，供下一次相近请求使用。',
        '检索历史并加权计算偏好；不把这些历史整段拼给规划模型。',
    ], '#eaf5fa')
    arrow(parts, 'M1405 1040H1420V237H1407', True)
    label(parts, 35, 1176, '检索对象是已确认的交互记录；取回的核心是设备状态和时间，不是参考脚本。', 'note')
    label(parts, 35, 1223, '本图只画论文语义向量＋FAISS方案；我们的字符哈希简化检索不属于本图。', 'note')
    svg.write_text('\n'.join(parts + ['</svg>']), encoding='utf-8')
    cairosvg.svg2png(url=str(svg), write_to=str(png), scale=1.5)
    svg.with_suffix('.中文.md').write_text(
        f'最后修改：{stamp}（Asia/Shanghai）\n\n# AdaHome原论文的检索与偏好预测\n\n'
        '依据https://arxiv.org/html/2607.18034v2 的§3.2、图3与附录C重绘。'
        '①意图短语整体编码；②已确认的历史向量、二元设备状态与时间；③FAISS取top-10并做余弦过滤；'
        '④命中时程序按similarity³及exp(-0.1×天数)加权估计设备激活概率，未命中时回到分类与规划；⑤确认反馈再存历史。'
        '编号与02、2.1共用，②a提取核心意图、②b检索偏好历史、②c加权预测设备状态、⑧保存偏好历史。未填入原文没有说明的相似度阈值数值。'
        'movie night只作原理示意，图未使用或改写本地Qwen轨迹。\n', encoding='utf-8')
    doc = ASSETS.parent / '2.1_AdaHome_三次调用的完整提示词与输出.md'
    content = doc.read_text('utf-8')
    pattern = r'<!-- figure:2_1_paper_retrieval -->[\s\S]*?<!-- /figure -->'
    if re.search(pattern, content):
        block = f'<!-- figure:2_1_paper_retrieval -->\n![AdaHome原论文的检索与偏好预测](assets/{png.name})\n\n[打开SVG](assets/{svg.name})\n<!-- /figure -->'
        content = re.sub(pattern, lambda _: block, content)
        content = re.sub(r'^最后修改：[^\n]*', '最后修改：' + stamp + '（Asia/Shanghai）', content, count=1)
        doc.write_text(content, encoding='utf-8')
    print(svg.name)
    print(png.name)


if __name__ == '__main__':
    main()
