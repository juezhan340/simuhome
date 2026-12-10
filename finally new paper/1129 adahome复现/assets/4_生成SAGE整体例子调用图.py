"""中文：从封存轨迹核对本例工具和模型，绘制第3章开头的整体调用顺序图。"""

from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
import importlib.util
import json
import re
import xml.etree.ElementTree as ET


ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[2]
RUN=PROJECT/'sageproject/deepseek_demo/outputs/run_v1'
MODULE=importlib.util.spec_from_file_location('sage_case_overview_style',ROOT/'4.1_生成MiniLM原理图.py')
V=importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(V)
D=V.DRAW


def box(parts,x,y,width,height,values,kind='program',size=24):
    """中文：Agent、非Agent工具和后台程序使用不同颜色，节点只保留职责与模型。"""
    colors={'agent':('#eee7fa','#b5a6cb'),'program':('#ffffff','#aebed0'),
            'model':('#e7f4ed','#a7cdb7'),'background':('#fff1de','#d9b98f')}
    fill,stroke=colors[kind]
    V.box(parts,x,y,width,height,values,fill,stroke,size)


def link(parts,path,both=False,event=False,marker=True):
    """中文：双向线表示调用及返回，橙色虚线表示条件通知。"""
    color='#bc7936' if event else '#627c96'
    dash=' stroke-dasharray="8 5"' if event else ''
    head=f' marker-end="url(#{"event" if event else "arrow"})"' if marker else ''
    tail=' marker-start="url(#arrow)"' if both else ''
    parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.5"{dash}{tail}{head}/>')


def audit():
    """中文：按真实Action入口去重统计，核对模型名、调用顺序和两次顶层请求。"""
    rows=[]
    actions=[]
    for path in sorted((RUN/'raw_calls').glob('call_*.json')):
        row=json.loads(path.read_text(encoding='utf-8'))
        if row.get('case')!='frige_door_light':
            continue
        rows.append(row)
        content=row['response']['choices'][0]['message'].get('content') or ''
        action=re.search(r'^Action\s*:\s*([^\r\n]+)',content,re.M)
        if action:
            actions.append(action.group(1).strip())
    agent_tools={'smartthings_tool','condition_checker_tool'}
    non_agents=set(actions)-agent_tools
    expected={'user_preference_tool','api_usage_planner','api_doc_retrieval','device_disambiguation',
              'get_attribute','python_interpreter','notify_on_condition_tool','execute_command'}
    assert non_agents==expected and len(non_agents)==8
    assert {r['request']['model'] for r in rows}=={'deepseek-flash'}
    counts=Counter(actions)
    assert counts['smartthings_tool']==2 and counts['condition_checker_tool']==1
    assert counts['notify_on_condition_tool']==1 and len(rows)==26
    assert [a for a in actions if a in agent_tools|{'user_preference_tool','notify_on_condition_tool'}]==[
        'user_preference_tool','smartthings_tool','condition_checker_tool','notify_on_condition_tool','smartthings_tool']
    requests=list((RUN/'cases/frige_door_light/top_requests').glob('request_*.json'))
    assert len(requests)==2
    return counts


def main():
    """中文：生成整体例子图、PNG和说明，不调用模型或修改实验轨迹。"""
    audit()
    now=datetime.now(timezone(timedelta(hours=8)))
    stamp=now.strftime('%Y-%m-%d %H:%M')
    stem=f'4_SAGE_整体例子调用顺序_v1_{now:%Y%m%d_%H%M%S}'
    p=[]
    D.text(p,32,44,'本例整体调用：“冰箱打开后，打开餐厅灯”',42,True)
    D.text(p,32,84,'3个Agent角色（①③④）｜8种被调用的非Agent工具｜⑥后台监控程序另计',32)
    D.text(p,32,122,'语言生成统一用deepseek-flash；历史检索用MiniLM；照片定位用CLIP。',32)
    D.card(p,32,150,1536,632,'#fbfcff','#c7d2e1')
    D.text(p,54,190,'A 第一次请求：用户发起，①按a → b → c → d调用',36,True)

    box(p,64,370,260,170,['① 主Agent','安排调用顺序','DeepSeek'],'agent',26)
    link(p,'M324 455H352',marker=False)
    link(p,'M352 270V684',marker=False)
    for center in [270,408,546,684]:
        link(p,f'M352 {center}H428',both=True)

    box(p,430,228,380,84,['a ② 用户偏好工具','查相关偏好'],'program',24)
    box(p,930,228,600,84,['MiniLM检索历史 → DeepSeek解释偏好'],'model',24)
    link(p,'M810 270H928')

    box(p,430,366,380,84,['b ③ 设备Agent','确认冰箱与餐厅灯'],'agent',24)
    link(p,'M810 408H928')
    for x,values,kind in [
        (930,['规划器','DeepSeek'],'model'),(1080,['查API','文档'],'program'),
        (1230,['照片定位','CLIP'],'model'),(1380,['读设备','状态'],'program')]:
        box(p,x,366,128,84,values,kind,22)
    for left,right in [(1058,1078),(1208,1228),(1358,1378)]:
        link(p,f'M{left} 408H{right}')

    box(p,430,504,380,84,['c ④ 条件Agent','生成并试跑开门判断'],'agent',24)
    link(p,'M810 546H928')
    for x,values,kind in [
        (930,['规划器','DeepSeek'],'model'),(1140,['查API文档','普通程序'],'program'),
        (1350,['Python试跑','普通程序'],'program')]:
        box(p,x,504,180,84,values,kind,22)
    link(p,'M1110 546H1138')
    link(p,'M1320 546H1348')

    box(p,430,642,380,84,['d ⑤ 条件注册工具','登记条件与后续任务'],'program',24)
    box(p,930,642,600,84,['⑥ 后台监控（普通程序）','反复检查条件，等待冰箱门打开'],'background',24)
    link(p,'M810 684H928')
    D.text(p,54,758,'工具结果交回调用它的Agent，再决定下一步。',22)
    D.text(p,700,758,'登记完成后先回复“已设置”，此时灯仍关。',22)

    D.card(p,32,816,1536,220,'#fbfdfc','#b5cfbf')
    D.text(p,54,856,'B 第二次请求：⑥检测到开门，经外围程序再次唤起①',36,True)
    link(p,'M1530 684H1554V798H44V944H62',event=True)
    box(p,64,896,340,96,['外围程序收到条件通知','再次发起开灯请求'],'background',22)
    box(p,460,896,240,96,['① 同一主Agent','选择设备工具'],'agent',24)
    box(p,756,896,260,96,['③ 设备Agent','安排开灯操作'],'agent',24)
    box(p,1072,896,460,96,['规划器（DeepSeek）→执行命令','餐厅灯打开'],'program',22)
    for left,right in [(404,458),(700,754),(1016,1070)]:
        link(p,f'M{left} 944H{right}')

    height=1060
    source='\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{height}" viewBox="0 0 1600 {height}">',
        '<title>SAGE本例整体调用：3个Agent角色、8种非Agent工具及后台条件通知</title>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto-start-reverse"><path d="M0 0L8 4L0 8Z" fill="#627c96"/></marker><marker id="event" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#bc7936"/></marker></defs>',
        f'<rect width="1600" height="{height}" fill="#ffffff"/>',
        '<g font-family="Microsoft YaHei, sans-serif">',*p,'</g></svg>',
    ])
    ET.fromstring(source)
    svg,png=ROOT/(stem+'.svg'),ROOT/(stem+'_preview.png')
    assert not svg.exists()
    svg.write_text(source,encoding='utf-8')
    D.cairosvg.svg2png(url=str(svg),write_to=str(png))
    (ROOT/(stem+'.中文.md')).write_text(
        f'最后修改：{stamp}（Asia/Shanghai）\n\n# 4 SAGE整体例子调用图\n\n'
        '图示frige_door_light的两次顶层请求。第一次由主Agent依次选偏好工具、设备Agent、条件Agent、注册工具；'
        '后台检测开门后，第二次由主Agent选择设备Agent完成开灯。3个Agent角色是①③④；8种非Agent工具按实际Action入口去重，'
        '规划器和文档工具在两处复用，只计一次；⑥后台另计。语言生成调用统一使用deepseek-flash，MiniLM负责文本检索，CLIP负责照片定位。'
        '不展示函数代码、接口参数或逐次模型响应，不重跑模型或改变正式结果。\n\n'
        f'![PNG预览]({png.name})\n',encoding='utf-8')
    print(svg.name)
    print(png.name)


if __name__=='__main__':
    main()
