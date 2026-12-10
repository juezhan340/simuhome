"""中文：突出LangChain与DeepSeek之间的往返，以及框架执行工具后的观察回填。"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import importlib.util
import json
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[2]
MODULE=importlib.util.spec_from_file_location('sage_interaction_layout',ROOT/'4.1_生成MiniLM原理图.py')
V=importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(V)
D=V.DRAW


def box(parts,x,y,width,height,values,fill='#eaf1ff',stroke='#bdcde9',size=24):
    """中文：模块只保留职责或传递内容，避免把参数清单放进交互图。"""
    V.box(parts,x,y,width,height,values,fill,stroke,size)


def arrow(parts,path):
    """中文：用有方向的连线区分请求、模型返回和观察回填。"""
    parts.append(f'<path d="{path}" fill="none" stroke="#627c96" stroke-width="3" marker-end="url(#arrow)"/>')


def main():
    """中文：核对真实工具选择后生成简洁交互图，不发模型请求、不执行设备操作。"""
    record=json.loads((PROJECT/'sageproject/deepseek_demo/outputs/run_v1/raw_calls/call_00133.json').read_text(encoding='utf-8'))
    assert record['case']=='frige_door_light'
    assert 'Action: user_preference_tool' in record['response']['choices'][0]['message']['content']
    assert 'tools' not in record['request']
    now=datetime.now(timezone(timedelta(hours=8)))
    stamp=now.strftime('%Y-%m-%d %H:%M')
    stem=f'4_SAGE_提示组装与模型接入_v3_{now:%Y%m%d_%H%M%S}'
    parts=[]
    D.text(parts,32,44,'2.2 LangChain与DeepSeek：模型选工具，框架执行工具',42,True)
    D.text(parts,32,84,'原SAGE使用LangChain；本轮通过DeepSeekChat接入模型，保留这条交互循环。',32)
    D.card(parts,32,128,568,570,'#f6f8fd','#bdcde9')
    D.text(parts,56,172,'本机：LangChain',36,True)
    box(parts,72,210,488,100,['A 组装提示','用户指令＋工具说明＋观察历史'])
    box(parts,634,220,292,88,['DeepSeekChat','API消息适配'],'#fff3e7','#dfc8b1',24)
    arrow(parts,'M560 260H632')
    arrow(parts,'M926 260H1054')
    D.text(parts,944,242,'API请求',22)
    box(parts,1056,208,480,280,['DeepSeek API','B 决定下一步','如：Action: user_preference_tool','并给出Action Input参数'],'#e7f4ed','#a7cdb7',24)
    arrow(parts,'M1056 456H562')
    D.text(parts,654,437,'返回：工具名＋参数',26,True)
    box(parts,72,390,488,132,['C 解析Action，执行Python工具','本例：调用用户偏好工具','得到真实工具结果'])
    arrow(parts,'M316 522V578')
    D.text(parts,338,558,'工具结果',22)
    box(parts,72,580,488,92,['D 把结果作为Observation追加历史','再发下一轮提示'])
    arrow(parts,'M72 626H46V260H70')
    D.text(parts,720,594,'一轮结束后：',26,True)
    D.text(parts,720,636,'工具结果随下一次提示再交给DeepSeek。',26)
    D.text(parts,720,676,'DeepSeek据此继续选工具，或给出最终回答。',26)
    box(parts,32,734,1536,82,['结束：DeepSeek返回Final Answer → LangChain返回最终回答，结束本次request。'],'#fff3e7','#dfc8b1',26)
    height=840
    source='\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{height}" viewBox="0 0 1600 {height}">',
        '<title>LangChain与DeepSeek的交互：提示、工具选择、工具执行和观察回填</title>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#627c96"/></marker></defs>',
        f'<rect width="1600" height="{height}" fill="#ffffff"/>',
        '<g font-family="Microsoft YaHei, sans-serif">',*parts,'</g></svg>',
    ])
    ET.fromstring(source)
    svg,png=ROOT/(stem+'.svg'),ROOT/(stem+'_preview.png')
    assert not svg.exists()
    svg.write_text(source,encoding='utf-8')
    D.cairosvg.svg2png(url=str(svg),write_to=str(png))
    (ROOT/(stem+'.中文.md')).write_text(
        f'最后修改：{stamp}（Asia/Shanghai）\n\n# 4 SAGE模型交互图\n\n'
        '图中A—D为本图步骤：组装提示、模型返回工具选择、框架执行工具、观察回填。'
        '这套编号与SAGE总架构模块编号分开使用。箭头明确表示LangChain向DeepSeek发送提示、'
        'DeepSeek返回工具名和参数，以及工具结果回填后的循环。模型参数与日志细节不放入本图。'
        '例子取自call_00133，不重跑模型或修改正式结果。\n\n'
        f'![PNG预览]({png.name})\n',encoding='utf-8')
    print(svg.name)
    print(png.name)


if __name__=='__main__':
    main()
