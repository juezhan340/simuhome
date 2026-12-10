"""中文：依据封存SAGE轨迹，将接入、条件触发和独立评分重画为论文式架构图。"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import argparse
import importlib.util
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
CASE = PROJECT/'sageproject/deepseek_demo/outputs/run_v1/cases/frige_door_light'
MODULE = importlib.util.spec_from_file_location('sage_paper_style', ROOT/'4.1_生成MiniLM原理图.py')
V = importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(V)
D = V.DRAW
FRIDGE = '51f02f33-4b43-11bf-2a6d-e7b5cf5be0ee'
LAMP = 'c4b4a179-6f75-48ed-a6b3-95080be6afc6'
STAMP = datetime.now(timezone(timedelta(hours=8)))


def text(parts, x, y, value, size=24, bold=False, color='#24374d'):
    """中文：绘制标签，遵守既有宽版字体与边界检查。"""
    V.label(parts, x, y, value, size, bold, color)


def box(parts, x, y, width, height, values, kind='program', size=24):
    """中文：用一致底色区分Agent、程序、状态与独立预期。"""
    colors = {'program':('#ffffff','#aebed0'), 'agent':('#eee7fa','#b5a6cb'),
              'data':('#e7f4ed','#a7cdb7'), 'expect':('#fff1de','#d9b98f'),
              'input':('#eaf1ff','#bdcde9')}
    fill, stroke = colors[kind]
    V.box(parts,x,y,width,height,values,fill,stroke,size)


def link(parts, path, event=False, marker=True):
    """中文：普通实线为调用或状态流；橙色虚线专用于外部事件与通知。"""
    color = '#bd7a34' if event else '#627c96'
    dash = ' stroke-dasharray="8 5"' if event else ''
    head = f' marker-end="url(#{"event" if event else "arrow"})"' if marker else ''
    parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.5"{dash}{head}/>')


def database(parts, x, y, width, height, values):
    """中文：圆柱表示状态或注册表，具体存储由节点标签注明。"""
    parts.append(f'<path d="M{x} {y+16}V{y+height-16}C{x} {y+height+7} {x+width} {y+height+7} {x+width} {y+height-16}V{y+16}Z" fill="#e7f4ed" stroke="#9bbda8" stroke-width="2"/>')
    parts.append(f'<ellipse cx="{x+width/2}" cy="{y+16}" rx="{width/2}" ry="16" fill="#f3faf6" stroke="#9bbda8" stroke-width="2"/>')
    for index,value in enumerate(values):
        V.centered(parts,x,y+54+26*index,width,[value],22)


def diamond(parts, x, y, width, height, values):
    """中文：菱形只表示程序判定，不将评分器画成模型角色。"""
    parts.append(f'<path d="M{x+width/2} {y}L{x+width} {y+height/2}L{x+width/2} {y+height}L{x} {y+height/2}Z" fill="#fff5e5" stroke="#d6b782" stroke-width="2"/>')
    V.centered(parts,x+width*.17,y+height/2-10,width*.66,values,24)


def header(title, subtitle):
    """中文：图题抓住核心，详细证据由正文和图中模块标签承载。"""
    parts=[]
    text(parts,32,44,title,42,True)
    text(parts,32,84,subtitle)
    return parts


def export(parts, height, stem, version, explanation):
    """中文：保存新版本SVG、PNG和配套说明，保留旧图不覆盖。"""
    name=f'{stem}_v{version}_{STAMP:%Y%m%d_%H%M%S}'
    svg,png=ROOT/(name+'.svg'),ROOT/(name+'_preview.png')
    source='\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{height}" viewBox="0 0 1600 {height}">',
        '<title>SAGE正式案例：论文式组件架构与独立评分</title>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#627c96"/></marker><marker id="event" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#bd7a34"/></marker></defs>',
        f'<rect width="1600" height="{height}" fill="#ffffff"/>',
        '<g font-family="Microsoft YaHei, sans-serif">',*parts,'</g></svg>'
    ])
    ET.fromstring(source)
    assert not svg.exists()
    svg.write_text(source,encoding='utf-8')
    D.cairosvg.svg2png(url=str(svg),write_to=str(png))
    (ROOT/(name+'.中文.md')).write_text(
        f'最后修改：{STAMP:%Y-%m-%d %H:%M}（Asia/Shanghai）\n\n# 4 SAGE论文式配图\n\n'+explanation+
        '\n\n①—⑥沿用第4文档源码架构编号，A/B/C为单图分区。只读封存数据，不重跑模型或修改正式成绩。\n\n'+
        f'![PNG预览]({png.name})\n',encoding='utf-8')
    return {'svg':svg.name,'png':png.name}


def initialization():
    """中文：以原模块、适配入口和运行依赖三层关系展示本机接入。"""
    p=header('2.1 组件接入：原版SAGE通过适配层使用本机依赖',
             '接口与工具职责保留；外围程序接好依赖并恢复本题状态，后续工具选择交给模型。')
    text(p,54,128,'A 外围Python程序初始化',28,True)
    box(p,54,154,300,84,['run_validation.py','设置本轮路径'],'program')
    box(p,432,154,420,84,['runtime.bootstrap()','安装模型／存储等适配'],'program')
    box(p,930,154,602,84,['原测试 setup()','独立test_id／写入快照／重置条件服务'],'program',22)
    link(p,'M354 196H430')
    link(p,'M852 196H928')
    for x,w in [(32,466),(564,470),(1100,468)]:
        D.card(p,x,282,w,588,'#fbfcfe','#c7d2e1')
    text(p,54,322,'B 原版模块',28,True)
    text(p,586,322,'本机适配入口',28,True)
    text(p,1122,322,'实际运行依赖',28,True)
    link(p,'M642 238V264H800V282')
    rows=[
        (350,['①②③④ 语言调用','原Agent／LLMChain'],['GPTConfig.instantiate','→ DeepSeekChat'],['deepseek-flash','现有DeepSeek API']),
        (480,['② 用户偏好工具','user_preference_tool'],['Chroma入口 → LightIndex','保留真实向量检索'],['MiniLM（CPU）','384维／精确余弦排序']),
        (610,['③a 设备照片消歧','原VlmDeviceDetector'],['Windows图片路径','本地CLIP权重加载'],['原版CLIP（CPU）','原照片／原图文匹配算法']),
        (740,['设备接口与⑥后台进程','共享本题设备状态'],['Mongo客户端入口','→ sqlite_store.Client'],None),
    ]
    for y,left,middle,right in rows:
        box(p,54,y,420,102,left,'agent' if y==350 else 'program',22)
        box(p,586,y,426,102,middle,'input',22)
        if right:
            box(p,1122,y,424,102,right,'data',22)
        else:
            database(p,1122,y,424,102,['SQLite：states.sqlite','工具与后台跨进程共享'])
        link(p,f'M474 {y+51}H584')
        link(p,f'M1012 {y+51}H1120')
    text(p,54,914,'C 本例：冰箱打开后开灯；恢复状态后由①动态选工具',28,True)
    database(p,54,942,590,112,['独立test_id／共10台设备','冰箱main门closed；灯off、level=0'])
    box(p,774,942,290,112,['① SAGE主Agent','决定工具与参数'],'agent',24)
    box(p,1272,942,260,112,['已注册的工具','执行并返回结果'],'program',24)
    link(p,'M1064 988H1270')
    link(p,'M1272 1028H1066')
    text(p,1135,976,'调用',22)
    text(p,1135,1062,'观察',22)
    link(p,'M644 998H772')
    text(p,658,986,'环境就绪',22)
    text(p,54,1092,'冰箱设备ID：'+FRIDGE,22)
    text(p,54,1128,'餐厅灯设备ID：'+LAMP,22)
    return export(p,1160,'4_SAGE简版初始化',3,'三层依赖接入图：原版模块、适配入口和实际运行依赖；底部连接本例独立状态与主Agent接管。')


def notification():
    """中文：把条件登记、独立监控和第二次Agent执行分区，明确通知与动作的区别。"""
    p=header('3.4 条件请求：登记一次，事件命中后再次调用Agent执行',
             '实线为调用或状态流；橙色虚线为测试事件与后台通知。本例分成request_001、request_002。')
    D.card(p,32,112,660,556,'#fafbff','#c7d2e1')
    D.card(p,724,112,844,556,'#fbfdfc','#b5cfbf')
    text(p,54,152,'A 登记条件：request_001',28,True)
    text(p,746,152,'B 程序等事件：⑥独立轮询',28,True)
    box(p,198,186,300,82,['① SAGE主Agent','冰箱打开后开餐厅灯'],'agent',24)
    box(p,54,346,278,88,['④ 条件子Agent','生成并试跑函数'],'agent',24)
    box(p,390,346,278,88,['⑤ 条件注册工具','登记函数与后续动作'],'program',24)
    link(p,'M260 268V300H194V344')
    link(p,'M54 390H42V228H196')
    text(p,56,320,'选择④',22)
    text(p,360,306,'接回函数名后选⑤',22)
    link(p,'M450 268V320H530V344')
    link(p,'M530 434V470H362V508')
    database(p,74,514,590,112,['is_main_fridge_door_open','notify_when=true；用户abhisek','后续动作：打开已识别的餐厅灯'])
    text(p,54,650,'已登记：门closed、函数False；餐厅灯仍off。',22)

    box(p,748,190,302,90,['原测试程序','将main门改为open'],'expect',24)
    database(p,1126,190,414,104,['同一SQLite设备状态','门open；灯仍off'])
    link(p,'M1050 234H1124',True)
    box(p,1086,364,430,106,['⑥ 条件后台进程','每10秒运行已登记函数','读取同一份设备状态'],'program',24)
    link(p,'M1333 294V362')
    box(p,748,364,282,106,['False → True','匹配notify_when=true'],'expect',22)
    link(p,'M1086 417H1032')
    link(p,'M1300 470V510H1544V417H1518')
    text(p,1230,544,'未命中则继续轮询',22)
    text(p,1230,586,'轮询不调用DeepSeek',22)
    link(p,'M664 570H1120V472')
    text(p,724,556,'函数＋触发配置',22)
    text(p,750,632,'通知内容：用户＋后续动作；此时灯仍off。',22)

    D.card(p,32,718,1536,352,'#fbfcff','#c7d2e1')
    link(p,'M748 418H710V696H20V830H52',True)
    text(p,54,758,'C 执行后续动作：request_002',28,True)
    box(p,54,786,320,88,['外围程序 listen(config)','重新调用coordinator.execute'],'program',22)
    box(p,430,786,250,88,['① 主Agent','选择设备工具'],'agent',24)
    box(p,738,786,300,88,['③ 设备子Agent','已知餐厅灯ID'],'agent',24)
    box(p,1094,786,438,88,['ExecuteCommandTool','main / switch / on / []'],'program',24)
    for a,b in [(374,428),(680,736),(1038,1092)]:
        link(p,f'M{a} 830H{b}')
    link(p,'M1312 874V948')
    text(p,1334,922,'fake_requests',22)
    database(p,1094,950,438,96,['同一SQLite写回','灯switch=on；level=0'])
    box(p,54,954,740,82,['request_002.before：门open／灯off','call_00153选③；call_00156执行开灯'],'input',24)
    text(p,54,1108,'餐厅灯设备ID：'+LAMP,22)
    text(p,54,1144,'冰箱设备ID：'+FRIDGE,22)
    text(p,54,1180,'④试跑中的错误与修正见正文3.3；发出通知与设备实际开灯属于两个时点。',22)
    return export(p,1210,'4_SAGE本例通知',3,'A区登记条件；B区共享状态与独立轮询；C区通知经外围程序触发第二次主Agent请求，设备命令写回SQLite。')


def evaluation():
    """中文：用直白文字说明提前定好的要求、读回的设备状态及是否通过。"""
    p=header('4 检查结果：冰箱打开后，餐厅灯到底开了没有？',
             '另一个程序读取模拟设备的状态来检查，不靠Agent一句“已经开灯”判断。')
    D.card(p,32,112,1536,282,'#fbfcff','#c7d2e1')
    text(p,54,152,'A 先看这道题的执行过程',28,True)
    times=[
        (54,'开始时','任务还没执行','关','关'),
        (440,'规则设置好','第一次请求结束','关','关'),
        (826,'测试模拟开门','准备执行开灯','开','仍关'),
        (1212,'开灯操作结束','第二次请求结束','开','开'),
    ]
    for x,title,record,door,lamp in times:
        box(p,x,194,334,164,[title,record,'冰箱门'+door,'餐厅灯'+lamp],'data' if lamp=='开' else 'input',24)
    for start,end in [(388,438),(774,824),(1160,1210)]:
        link(p,f'M{start} 276H{end}')
    D.card(p,32,422,1536,700,'#fcfcfb','#d5d1c9')
    text(p,54,466,'B 最后检查：灯的实际状态有没有达到提前定好的要求？',28,True)
    box(p,54,522,506,224,['提前定好的要求','冰箱门打开、操作完成后','餐厅灯开关显示“开”','或者亮度大于0'],'expect',26)
    box(p,1038,522,506,224,['执行后读到的状态','检查程序从模拟后端读取','餐厅灯开关显示“开”','亮度为0'],'data',26)
    diamond(p,634,550,332,184,['灯的状态','符合要求吗？'])
    link(p,'M560 642H632')
    link(p,'M1038 642H968')
    text(p,576,614,'要求',22)
    text(p,974,614,'读回',22)
    link(p,'M800 734V818')
    text(p,820,784,'是',24)
    box(p,610,822,380,104,['这题通过','灯开关已显示“开”'],'data',28)
    link(p,'M882 688H1006V780H1304V824')
    text(p,1110,770,'否',24)
    box(p,1114,826,388,94,['这题不通过','灯仍关，而且亮度为0'],'program',24)
    text(p,508,968,'本例开关已经显示“开”，所以通过；不要求两项都满足。',24)
    box(p,54,1002,1490,90,['上面四个时点帮助说明过程，这道题最后只检查灯的开关或亮度。','Agent说“已完成”不代替设备状态检查；本轮14题中11题通过。'],'program',24)
    text(p,54,1162,'检查的是这盏餐厅灯，设备编号：'+LAMP,22)
    return export(p,1190,'4_评分',5,'上方展示执行过程；下方直接比较提前定好的要求与执行后读到的灯状态。开关显示开或亮度大于0就通过，保留原有检查标准。')


def main():
    """中文：核对封存状态后生成配图，也可只更新第4章检查图。"""
    parser=argparse.ArgumentParser(description='生成SAGE论文式架构图')
    parser.add_argument('--only-evaluation',action='store_true',help='只生成第4章检查结果图')
    args=parser.parse_args()
    first=json.loads((CASE/'top_requests/request_001.json').read_text(encoding='utf-8'))
    second=json.loads((CASE/'top_requests/request_002.json').read_text(encoding='utf-8'))
    for state,door,lamp in [(first['before'],'closed','off'),(first['after'],'closed','off'),
                            (second['before'],'open','off'),(second['after'],'open','on')]:
        assert state[FRIDGE]['main']['contactSensor']['contact']['value']==door
        assert state[LAMP]['main']['switch']['switch']['value']==lamp
        assert state[LAMP]['main']['switchLevel']['level']['value']==0
    assert json.loads((CASE/'result.json').read_text(encoding='utf-8'))['passed']
    path=ROOT/'4_SAGE实例配图清单.json'
    figures=json.loads(path.read_text(encoding='utf-8'))
    if args.only_evaluation:
        figures['evaluation']=evaluation()
    else:
        figures.update(initialization=initialization(),notification=notification(),evaluation=evaluation())
    path.write_text(json.dumps(figures,ensure_ascii=False,indent=2),encoding='utf-8')
    path.with_suffix('.中文.md').write_text(
        f'最后修改：{STAMP:%Y-%m-%d %H:%M}（Asia/Shanghai）\n\n# 4 SAGE实例配图清单\n\n'
        '初始化、通知和评分使用论文式架构图；CLIP保留原照片案例图；总体源码架构图保持原样。\n\n```json\n'+
        json.dumps(figures,ensure_ascii=False,indent=2)+'\n```\n',encoding='utf-8')
    print(json.dumps(figures,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
