"""中文：依据C017封存请求展示CIDER本地工作流的模型调用、system与user组装。"""

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import importlib.util
import json
import re
import xml.etree.ElementTree as ET

import cairosvg


ROOT = Path(__file__).resolve().parent
DOC = ROOT.parent / '5_CIDER_本地Qwen4B简版复现.md'
PROJECT = ROOT.parents[2]
TRACE = PROJECT / 'cider_lite_demo/outputs/run_v2/cider/C017/raw_calls'
SPEC = importlib.util.spec_from_file_location('cider_arch_style', ROOT / '5_绘制CIDER科研架构图.py')
D = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(D)


def verify_trace():
    """中文：只读取三次真实请求，确认消息角色、字段来源及选中计划，不调用模型。"""
    expected = {'parse': {'utterance', 'user_context', 'devices'},
                'plans': {'utterance', 'intent', 'evidence', 'candidate_count'},
                'select': {'utterance', 'context', 'valid_plans'}}
    traces = {}
    for stage, keys in expected.items():
        record = json.loads((TRACE / f'C017_{stage}.json').read_text(encoding='utf-8'))
        messages = record['request']['messages']
        assert [m['role'] for m in messages] == ['system', 'user']
        assert messages[0]['content'].startswith('Do not repeat conclusions.')
        user = json.loads(messages[1]['content'])
        assert set(user) == keys
        traces[stage] = user
    assert len(traces['parse']['devices']) == 15
    assert set(traces['parse']['user_context']) == {'id', 'room', 'focus'}
    assert len(traces['plans']['evidence']['devices']) == 8
    assert traces['plans']['candidate_count'] == 2
    assert traces['plans']['evidence']['context']['preferences']['normal_living_brightness'] == 37
    assert traces['select']['context'] == traces['plans']['evidence']['context']
    assert len(traces['select']['valid_plans']) == 2


def prompt_panel(parts, x, y, width, title, lines, system=False):
    """中文：只展示system要求与user材料，用短例子代替字段清单。"""
    color, fill = (D.PURPLE, '#f4f0fa') if system else (D.GREEN, '#f2f8f5')
    height = 89 if system else 100
    D.rect(parts, x, y, width, height, fill, '#c8badd' if system else '#b5d2c3', 5)
    D.text(parts, x+14, y+27, title, 20, True, color)
    for index, line in enumerate(lines):
        D.text(parts, x+14, y+61+index*28, line, 20, limit=width-28)


def build():
    """中文：用三个模型阶段和两个程序阶段概括编排，所有编号名称沿用首图。"""
    p=[]
    D.text(p,32,45,'CIDER工作流编排：程序串联同一个Qwen4B',33,True)
    D.text(p,34,78,'只看是否调用模型，以及每次system要求什么、user提供什么。例子取自本地C017。',21,color=D.MUTED)
    D.text(p,34,115,'准备：①家庭资料 → ②本体与规则构建（离线DeepSeek）→ ③本体知识图谱',21,color=D.GREEN)
    D.rect(p,32,137,1736,50,'#f3f6fa','#c2ccd8',5)
    D.text(p,50,170,'用户原句：客厅灯调成我平时喜欢的亮度',24,True)

    # 中文：三个小模型阶段只保留同粒度的system、user和结果示例。
    for x,w,title,label in [(32,400,'④ 意图解析','调用Qwen'),
                            (730,490,'⑥ 计划生成','调用Qwen'),
                            (1254,514,'⑦ 计划选择','按需调Qwen')]:
        D.rect(p,x,220,w,342)
        D.text(p,x+16,255,title,25,True)
        D.badge(p,x+w-138,231,122,label,size=18)
    prompt_panel(p,48,284,368,'SYSTEM：当前任务要求',
                 ['解析原句，识别目标及上下文依赖'],True)
    prompt_panel(p,48,390,368,'USER：原句＋家庭现场资料',
                 ['“客厅灯调成我平时喜欢的亮度”','＋用户位置与设备目录'])
    D.text(p,50,535,'返回：目标、房间等解析结果',21,limit=364)

    # 中文：⑤由程序检索，不虚构这一阶段的模型提示词。
    D.rect(p,466,220,230,342,'#f2f8f5','#aacaba')
    D.text(p,482,255,'⑤ 相关子图检索',23,True,limit=198)
    D.text(p,483,317,'程序查询③知识图谱',18,limit=196)
    D.text(p,483,380,'例：查到用户偏好',21,limit=196)
    D.text(p,483,416,'客厅灯亮度37',23,True,D.GREEN,limit=196)
    D.text(p,483,478,'不组装模型提示词',18,color=D.MUTED,limit=196)
    D.text(p,483,535,'不调用模型',21,True,D.GREEN,limit=196)
    for left,right in [(432,462),(696,726),(1220,1250)]:
        D.arrow(p,f'M{left} 403H{right}')

    prompt_panel(p,746,284,458,'SYSTEM：当前任务要求',
                 ['按设备能力与用户偏好生成计划'],True)
    prompt_panel(p,746,390,458,'USER：原句＋前序结果',
                 ['原句＋④的解析结果','＋⑤查到的偏好“亮度37”'])
    D.text(p,748,535,'例：候选为“设亮度37”或“只开灯”',21,limit=454)
    prompt_panel(p,1270,284,482,'SYSTEM：当前任务要求',
                 ['选择最符合需求的合法计划'],True)
    prompt_panel(p,1270,390,482,'USER：原句＋选优所需资料',
                 ['原句＋偏好37','＋程序检查后的合法候选计划'])
    D.text(p,1272,535,'例：选中“设亮度37”',21,limit=478)

    # 中文：保留影响调用次数的分支，以及每次重新组装上下文的核心规则。
    D.text(p,34,603,'⑦先由程序检查：多个合法候选才调Qwen，只有一个则直接采用，没有则返回失败。',22)
    D.text(p,34,635,'每次重新拼system＋user；只传当前需要的资料和前序结果，不自动共享整段聊天历史。',22,color=D.MUTED)
    D.rect(p,32,662,1736,65,'#f2f8f5','#aacaba',5)
    D.text(p,50,703,'⑧ 执行与响应：程序执行选中计划，客厅灯亮度30→37；不再调用小模型。',24,True)
    return '\n'.join([
        '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="745" viewBox="0 0 1800 745">',
        '<title>CIDER简化工作流：模型调用与system、user的例子</title>',
        '<desc>①至⑧沿用首图名称，重点区分模型阶段和程序阶段，仅展示system与user级别的上下文组装。</desc>',
        '<defs><marker id="flow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#7a8b9e"/></marker></defs>',
        '<rect width="1800" height="745" fill="white"/>',
        '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">',*p,'</g></svg>',
    ])


def update_doc(svg,png,stamp):
    """中文：移除旧编排小节，将简化图直接放到第一张科研架构图之后。"""
    doc=DOC.read_text(encoding='utf-8-sig')
    pattern=r'<!-- section:5_orchestration -->[\s\S]*?<!-- /section:5_orchestration -->\n*'
    doc=re.sub(pattern,'',doc,count=1)
    section=('\n\n<!-- section:5_orchestration -->\n'
             '### 1.2 本地工作流编排：哪些步骤调用模型，提示怎样组装\n\n'
             '**本地工作流编排：system给要求，user给本次需要的材料。** 下图沿用上图编号，以C017说明本地Qwen4B的实际编排；提示词为本次实现的概括。\n\n'
             f'![CIDER简化工作流：模型调用与system、user示例](assets/{png.name})\n\n'
             f'[打开工作流SVG](assets/{svg.name})\n\n'
             '外围程序决定顺序、检索和分支，将前一步需要的结果装入下一次user；各次调用不会自动继承完整聊天。⑦先检查合法性，多个合法候选才调用模型选优。隐藏答案与事后评分不进入模型请求。\n'
             '<!-- /section:5_orchestration -->')
    anchor='<!-- /figure:5_research_arch -->'
    assert doc.count(anchor)==1
    doc=doc.replace(anchor,anchor+section,1)
    doc=re.sub(r'^最后修改：[^\n]*',f'最后修改：{stamp}（Asia/Shanghai）',doc,count=1)
    DOC.write_text(doc,encoding='utf-8')


def main():
    """中文：核对封存证据，保存新版本图与说明，再更新主文档。"""
    verify_trace()
    now = datetime.now(ZoneInfo('Asia/Shanghai'))
    stamp = now.strftime('%Y-%m-%d %H:%M')
    stem = f'5_CIDER_工作流编排与上下文_v3_{now:%Y%m%d_%H%M%S}'
    svg, png = ROOT / (stem + '.svg'), ROOT / (stem + '_preview.png')
    source = build()
    ET.fromstring(source)
    svg.write_text(source, encoding='utf-8')
    cairosvg.svg2png(bytestring=source.encode('utf-8'), write_to=str(png))
    update_doc(svg, png, stamp)
    note = (f'最后修改：{stamp}（Asia/Shanghai）\n\n# 5 CIDER工作流编排与上下文\n\n'
            '图中system/user材料由run_v2中C017的parse、plans、select三次真实请求核对。'
            '编号名称沿用第一张科研架构图；本图仅描述本地简版的编排实现，不将提示词或单候选跳过选优的分支归为论文原版细节。'
            '④解析请求只含用户ID、位置、注意对象和设备目录；偏好亮度37出现在⑤组装的context，并进入⑥与⑦。'
            '本轮未连接真实HA，执行状态不回写长期图谱。\n\n'
            f'![预览]({png.name})\n\n[SVG]({svg.name})\n')
    (ROOT / (stem + '.中文.md')).write_text(note, encoding='utf-8')
    print(f'SVG={svg}\nPNG={png}\nDOC={DOC}')


if __name__ == '__main__':
    main()
