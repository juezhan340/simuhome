"""中文：根据已有MiCU实验生成三张编号流程图和高清PNG，不触发模型或重跑实验。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import json
import cairosvg

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
EXPERIMENT = PROJECT / 'micu_token_demo'
NOW = datetime.now(ZoneInfo('Asia/Shanghai'))
VERSION = NOW.strftime('%Y%m%d_%H%M%S')
STAMP = NOW.strftime('%Y-%m-%d %H:%M')


def read(path):
    """中文：只读取已冻结数据与正式结果。"""
    return json.loads(path.read_text(encoding='utf-8'))


def begin(height, title, subtitle):
    """中文：统一使用与第2文档相近的浅色卡片、中文字体和箭头。"""
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}">',
            f'<title>{escape(title)}</title>',
            '<style>text{font-family:"Microsoft YaHei",sans-serif;fill:#21364d}.title{font-size:27px;font-weight:700}.head{font-size:23px;font-weight:700}.body{font-size:21px}.small{font-size:18px}.code{font-family:Consolas,"Microsoft YaHei",monospace;font-size:21px}.arrow{stroke:#8195ab;stroke-width:2;fill:none;marker-end:url(#a)}</style>',
            '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#8195ab"/></marker></defs>',
            f'<rect width="1200" height="{height}" fill="#f5f7fb"/>',
            f'<text x="35" y="45" class="title">{escape(title)}</text>',
            f'<text x="35" y="80" class="small">{escape(subtitle)}</text>']


def box(parts, x, y, w, h, title, lines, fill='#eaf1fb'):
    """中文：卡片正文按人工核对的行宽排版，避免长中文自动溢出。"""
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="#bccdde"/>')
    label(parts, x+22, y+38, title, 'head')
    for index, line in enumerate(lines):
        label(parts, x+22, y+80+index*35, line)


def label(parts, x, y, text, css='body'):
    """中文：转义特殊token和JSON中的符号，保留可读的原始字段。"""
    parts.append(f'<text x="{x}" y="{y}" class="{css}">{escape(text)}</text>')


def arrow(parts, path):
    """中文：箭头表示宿主的数据处理顺序，训练与推理分图展示。"""
    parts.append(f'<path d="{path}" class="arrow"/>')


def export(parts, stem, explanation):
    """中文：新图使用带版本时间的文件名，同时生成两倍PNG和同名中文说明。"""
    name = f'3_MiCU_{stem}_v1_{VERSION}'
    svg = ROOT / (name+'.svg')
    if svg.exists():
        raise FileExistsError('不覆盖既有SVG，请用新的版本时间重新生成')
    svg.write_text('\n'.join(parts+['</svg>']), encoding='utf-8')
    png = ROOT / (name+'_preview.png')
    cairosvg.svg2png(url=str(svg), write_to=str(png), scale=2)
    (ROOT/(name+'.中文.md')).write_text(f'最后修改：{STAMP}（Asia/Shanghai）\n\n# 3 MiCU：{stem}配图说明\n\n{explanation}\n\nSVG源文件与同名_preview.png一同保留，主文档引用PNG。图中数值来自micu_token_demo的冻结数据与正式test_v1结果。\n', encoding='utf-8')
    return {'svg':svg.name,'png':png.name}


def main():
    """中文：训练、同题推理和评测分别成图，编号①—⑩与总文档章节对应。"""
    manifest = read(EXPERIMENT/'data/manifest.json')
    result = read(EXPERIMENT/'outputs/test_v1/summary.json')['groups']
    case = next(c for c in read(EXPERIMENT/'data/test.json') if c['id']=='test_light_max_00_1')
    figures = {}
    p = begin(960, '训练：先让一个token学会代表完整设备规格', '本图对应①—④；DeepSeek辅助离线出材料，本地Qwen3-0.6B实际更新参数。')
    box(p,35,105,1130,145,'① 准备并冻结数据：程序定能力，DeepSeek写中文表述',[
        '4类设备各两种范围，共8种规格；标准答案由程序根据规格、意图与目标房间计算。',
        f'{manifest["split_counts"]["train"]}道训练题／64道验证题／128道测试题；指令句式去重，测试题不进入训练。'])
    arrow(p,'M305 250V285')
    box(p,35,298,540,225,'② 双向映射训练：192条，3轮',[
        '<spec_token_7> → 完整设备规格',
        'brightness为整数1～10；power为布尔开关',
        '完整设备规格 → <spec_token_7>',
        '这个token从随机向量开始学习。'],'#f0effc')
    arrow(p,'M575 410H613')
    box(p,625,298,540,225,'③ 规格问答训练：512条，3轮',[
        '输入：<spec_token_7>＋规格问题',
        '问：主要数值动作？  答：brightness',
        '问：最大合法值？    答：10',
        '检查模型能否使用规格中的具体约束。'],'#edf6f1')
    arrow(p,'M895 523V555H600V587')
    box(p,35,600,1130,205,'④ 指令训练与保存：同一题分别用完整、压缩输入',[
        '924题 × 两种输入＝1848条任务训练样本，训练2轮。',
        '真实更新：LoRA r16权重＋8个新增token向量；原始基座文件保留。',
        '保存：各阶段适配器、token向量、tokenizer；重新加载后核对向量哈希。',
        '最终同一个模型支持完整规格和压缩规格，供后面的公平对比。'],'#eaf5fa')
    label(p,35,855,'本机简化：0.6B＋LoRA适配8GB显存；论文采用4B全参数训练。','small')
    label(p,35,889,'这次只验证规格token机制；课程学习、强化学习、FP8和推测解码不在本次范围。','small')
    figures['training'] = export(p,'规格token训练','对应正文①数据准备、②双向映射、③规格问答、④指令训练和保存。三阶段按顺序真实训练，DeepSeek只负责离线辅助。')

    p = begin(1000, '答题：同一需求只替换规格字段，动态状态保留', f'实际冻结例题：{case["id"]}；两种输入使用同一份训练后权重。')
    box(p,35,105,1130,185,'⑤ 读取新需求和当前设备：名称相同，房间、ID、状态不同',[
        '用户：“客厅的阅读灯，亮度调到最高”',
        '书房：dev_624，阅读灯，power=true，当前brightness=1。',
        '客厅：dev_905，阅读灯，power=false，当前brightness=6。'])
    arrow(p,'M305 290V325')
    arrow(p,'M895 290V325')
    box(p,35,338,540,220,'⑥ 完整输入：spec写完整说明',[
        'dev_624：brightness范围1～100。',
        'dev_905：brightness范围1～10。',
        '另有power布尔开关、类型等完整说明。',
        '这里为原规格文字的节选。'],'#fff3e8')
    box(p,625,338,540,220,'⑥ 压缩输入：spec只写特殊token',[
        'dev_624 → <spec_token_1>',
        'dev_905 → <spec_token_7>',
        '每个规格标记实际只占1个token。',
        '标记后不附加规格解释或正确答案。'],'#edf6f1')
    arrow(p,'M305 558V590H600V624')
    arrow(p,'M895 558V590H600')
    box(p,35,637,1130,170,'⑦ 本地Qwen真实生成：两种输入都选中客厅设备，输出相同动作',[
        '{"device":"dev_905","action":"brightness","value":10}',
        '该参数来自设备上限10，不能照搬另一盏灯的上限100。',
        '这是动作解析结果，本次没有连接HA或执行物理设备。'],'#eaf5fa')
    label(p,35,857,'宿主负责按注册规格选择token；模型负责理解token。推理时不再调用DeepSeek。','small')
    label(p,35,891,'spec以外的设备ID、房间、名称、状态保持一致；完整与压缩请求用相同输出格式。','small')
    label(p,35,925,'题目的expected、intent、target_room、spec_id都不发送给模型。','small')
    figures['inference'] = export(p,'同题完整与压缩输入','对应正文⑤读取用户需求及动态设备、⑥组装完整或压缩输入、⑦本地模型实际输出。例题目标设备为客厅dev_905，最大亮度10。')

    p = begin(1080, '评测：先核对题目预期，再检查模型是否真的依赖token', '独立预期在①出题时已冻结；评分发生在⑦模型回答之后，不把答案反馈回去修正。')
    box(p,35,105,540,235,'⑧ 从冻结题目读取独立预期',[
        '目标设备：dev_905（客厅阅读灯）',
        '动作：brightness',
        '参数：整数10',
        '来源：题目要求“最高”＋该规格上限10。'])
    box(p,625,105,540,235,'⑦ 读取模型实际生成的回答',[
        'device：dev_905',
        'action：brightness',
        'value：10',
        '这份回答是模型输出，不是后端回读状态。'],'#edf6f1')
    arrow(p,'M305 340V370H600V403')
    arrow(p,'M895 340V370H600')
    box(p,35,416,1130,135,'⑨ 程序严格比较：字段、类型、设备、动作和值全部一致才通过',[
        '能解析成JSON只满足格式要求；选错房间、动作或参数仍算失败。',
        '完整、压缩两组分别答同样128题；测试失败不重试、不把正确答案回传模型。'],'#eaf5fa')
    arrow(p,'M600 551V589')
    box(p,35,602,1130,235,'⑩ 干预规格token：核对参数是否随规格改变',[
        '同一需求、设备ID和当前状态保持不变，只交换同类的两个规格token。',
        '<spec_token_7>（范围1～10） → value=10',
        '换成 <spec_token_1>（1～100）→ value=100；此时预期也必须改为100。',
        '72道题的参数应当变化，72道全部跟随正确；全体按交换后预期为128/128。'],'#f0effc')
    label(p,35,890,f'同一训练后模型：完整 {result["trained_full"]["passed"]}/128；压缩 {result["trained_compressed"]["passed"]}/128；移除规格 {result["trained_masked"]["passed"]}/128。','head')
    label(p,35,933,'交换组与原答案仍匹配56/128，因为这56题答案本来不变；不能把它当作交换后正确率。','small')
    label(p,35,973,'结论范围：8种已知规格、4种明确意图；没有测试未知规格或HA实际执行。','small')
    figures['evaluation'] = export(p,'独立预期与token干预评测','对应正文⑧读取出题时冻结的预期、⑨逐字段严格比较、⑩移除与交换token干预。交换组按交换后的规格计算预期，避免把56/128原答案匹配误解成失败。')
    path = ROOT/'3_MiCU配图清单.json'
    path.write_text(json.dumps(figures, ensure_ascii=False, indent=2), encoding='utf-8')
    path.with_suffix('.中文.md').write_text(f'最后修改：{STAMP}（Asia/Shanghai）\n\n# 3 MiCU配图清单\n\ntraining对应①—④；inference对应⑤—⑦；evaluation对应⑧—⑩并引用⑦。各项记录最新一轮生成的SVG与PNG文件名，主文档使用同名PNG。\n\n```json\n'+json.dumps(figures,ensure_ascii=False,indent=2)+'\n```\n',encoding='utf-8')
    print(json.dumps(figures, ensure_ascii=False))


if __name__ == '__main__':
    main()
