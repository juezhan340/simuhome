"""中文：将05、06、07的十一张旧图重排为小字号、横向及分支式科研图。"""

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from html import escape
from functools import lru_cache
import json
import re
import xml.etree.ElementTree as ET

import cairosvg
from PIL import ImageFont


ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parent
PROJECT = DOCS.parents[1]
W = 1600
INK, MUTED, EDGE = '#203047', '#64748a', '#8294a7'
COLORS = {'data': ('#f0f8f3', '#aacabb'), 'model': ('#f3eef9', '#c4b5d8'),
          'program': ('#f4f7fb', '#becbd9'), 'check': ('#fff7ec', '#d9c19b')}
NOW = datetime.now(ZoneInfo('Asia/Shanghai'))
STAMP = NOW.strftime('%Y-%m-%d %H:%M')
VERSION = NOW.strftime('%Y%m%d_%H%M%S')


@lru_cache(maxsize=64)
def font(size, bold=False):
    """中文：用实际中文字体测量字宽，禁止标签越出模块。"""
    return ImageFont.truetype(str(Path('C:/Windows/Fonts') / ('msyhbd.ttc' if bold else 'msyh.ttc')), size)


def text(p, x, y, value, size=20, bold=False, color=INK, width=None):
    """中文：输出可选中的SVG文字，并检查文字与画布边界。"""
    measured = font(size, bold).getlength(value)
    assert measured <= (W - x - 15 if width is None else width), (value, measured, width)
    p.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(value)}</text>')


def box(p, x, y, w, h, title, lines=(), kind='program', size=20, head=24):
    """中文：以紧凑模块承载职责、关键数据和结果，取消大字号长段落卡片。"""
    fill, stroke = COLORS[kind]
    p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
    text(p, x + 17, y + 33, title, head, True, width=w-32)
    for i, line in enumerate(lines):
        baseline = y + 70 + i*31
        assert baseline+7 <= y+h-5, (title, line, baseline, y+h)
        text(p, x + 17, baseline, line, size, width=w-32)


def arrow(p, path, knowledge=False, head=True, dashed=False):
    """中文：实线标记流程，绿色虚线标记知识或记忆支持。"""
    color = '#3b8277' if knowledge else EDGE
    dash = ' stroke-dasharray="6 4"' if dashed else ''
    marker = f' marker-end="url(#{"k" if knowledge else "a"})"' if head else ''
    p.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.1" stroke-linejoin="round"{dash}{marker}/>')


def start(title, subtitle):
    """中文：使用白色画布、细边框和小标题，减少页面垂直占用。"""
    p=[]
    text(p, 32, 44, title, 31, True)
    text(p, 33, 78, subtitle, 20, color=MUTED)
    return p


def export(p, height, group, key, stem, description):
    """中文：每张图保存新SVG、同名PNG及中文说明，不覆盖历史资源。"""
    prefix = {'5': '5_CIDER', '6': '6_Harmony', '7': '7_HARMONY_MCP'}[group]
    version = 'v4' if group == '5' else 'v3'
    base=f'{prefix}_{stem}_紧凑_{version}_{VERSION}'
    svg, png=ROOT/(base+'.svg'), ROOT/(base+'_preview.png')
    source='\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{height}" viewBox="0 0 1600 {height}">',
        f'<title>{escape(description)}</title>',
        '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#8294a7"/></marker><marker id="k" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#3b8277"/></marker></defs>',
        f'<rect width="1600" height="{height}" fill="white"/>',
        '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">', *p, '</g></svg>',
    ])
    xml=ET.fromstring(source)
    assert all(float(e.attrib['y']) <= height-10 for e in xml.iter() if e.tag.endswith('text'))
    assert not svg.exists()
    svg.write_text(source, encoding='utf-8')
    cairosvg.svg2png(bytestring=source.encode('utf-8'), write_to=str(png))
    svg.with_suffix('.中文.md').write_text(
        f'最后修改：{STAMP}（Asia/Shanghai）\n\n# {prefix}紧凑配图：{stem}\n\n{description}\n\n'
        '画布1600像素宽，正文18～21像素、模块标题22～24像素，横向排列或分支汇合。'
        '保留原编号、关键数值与实验边界；仅重绘图表，没有运行模型或设备。\n\n'
        f'![预览]({png.name})\n\n[SVG]({svg.name})\n', encoding='utf-8')
    return {'group': group, 'key': key, 'svg': svg.name, 'png': png.name}


def cider():
    """中文：压缩05四张旧图，原来新增的科研架构与提示编排两图不改。"""
    record=json.loads((PROJECT/'cider_lite_demo/outputs/run_v2/cider/C017/result.json').read_text(encoding='utf-8'))
    assert record['pipeline']['selected_index']==0 and record['grading']['passed']
    out=[]
    p=start('CIDER原文流程：离线建知识，在线解析、检索与选优', '①—⑧沿用首图名称；下方是原论文流程，本地替换与限制见实例。')
    text(p,32,116,'离线知识构建',22,True)
    box(p,32,139,360,160,'① 家庭资料',['房间、设备、能力与状态','用户偏好和已有自动化'], 'data')
    box(p,445,139,650,160,'② 本体与规则构建',['基础本体 → 个性化知识 → 常识关联规则','离线云模型：Gemini 2.5 Flash'], 'model')
    box(p,1150,139,418,160,'③ 本体知识图谱',['保存家庭事实、偏好与关联规则','为在线解析、检索和检查提供知识'], 'data')
    arrow(p,'M392 219H440');arrow(p,'M1095 219H1145')
    text(p,32,352,'在线端侧推理',22,True)
    text(p,650,352,'Gemma-3-12B与外围程序协作',20,color=MUTED)
    nodes=[(32,270,'④ 意图解析',['模型填语义模板','程序映射五类指令'],'model'),
           (335,250,'⑤ 相关子图检索',['程序按意图选择种子','取得设备、状态、偏好'],'data'),
           (620,270,'⑥ 计划生成',['模型生成必需计划集','或多份候选计划'],'model'),
           (925,290,'⑦ 计划选择',['先检查冲突与合法性','再评价、选出有效计划'],'check'),
           (1250,318,'⑧ 执行与响应',['调用设备、返回结果','状态变更用于图谱维护'],'program')]
    for x,w,title,lines,kind in nodes:box(p,x,380,w,165,title,lines,kind,19,23)
    for a,b in [(302,330),(585,615),(890,920),(1215,1245)]:arrow(p,f'M{a} 465H{b}')
    arrow(p,'M1359 299V328H460V375',True,True,True)
    text(p,32,598,'③同时辅助④、⑤、⑦；⑦→⑥的冲突修订来自原文案例，本地简版未接通。',20,color=MUTED)
    text(p,32,632,'论文的图谱维护与修订能力不能自动算作本地demo已实现；本地在线使用Qwen4B。',20,color=MUTED)
    out.append(export(p,660,'5','5_arch','论文整体架构','CIDER原文离线与在线主流程，保留模型角色与本地实现边界。'))

    p=start('C017离线准备：偏好37来自档案，DeepSeek补充关系', '①—③对应家庭资料、规则构建与知识图谱；评分材料不进入在线请求。')
    box(p,32,130,480,230,'① 家庭资料',['4个房间，15台设备','living.light：brightness=30，power=false','color_temp=4000；用户平时偏好亮度37'], 'data',19)
    box(p,560,130,480,230,'② 本体与规则构建',['DeepSeek：发现关联 → 生成规则 → 审阅','3条禁止规则＋3条推荐规则','偏好37由人工档案给定，不是云模型猜测'], 'model',19)
    box(p,1080,130,488,230,'③ 本体知识图谱',['RDFLib保存134条三元组','设备、房间、状态、偏好与规则','受限JSON规则，省略完整OWL/SWRL'], 'data',20)
    arrow(p,'M512 245H555');arrow(p,'M1040 245H1075')
    box(p,32,417,840,130,'在线资料准备完成',['后续④—⑧使用本地Qwen4B，离线云模型不再逐题参与','三组对照使用相同家庭资料，规则按本家庭策略解释'], 'program',20)
    box(p,920,417,648,130,'另行冻结的评测材料',['五类各5题，共25题；DeepSeek改写并复核题面','隐藏类别与独立预期不送给在线模型'], 'check',20)
    text(p,32,591,'本次只调整配图；家庭档案、冻结测试与原始模型记录均保持。',19,color=MUTED)
    out.append(export(p,620,'5','5_prepare','C017离线准备','C017家庭资料、DeepSeek规则和RDF知识的来源，以及评测材料的独立性。'))

    p=start('C017在线处理：检索偏好，生成候选，选择亮度37', '真实轨迹：④类别被误判为c，最终动作通过；分类与执行分别判断。')
    box(p,32,110,1536,85,'用户原句：客厅灯调成我平时喜欢的亮度',[], 'program')
    arrow(p,'M252 195V234')
    box(p,32,239,440,173,'④ 意图解析',['Qwen：room=living，目标类型light','goal_driven=true → 程序映射c','题目独立类别为d，此处保留模型错误'], 'model',19)
    box(p,520,239,1048,173,'⑤ 相关子图检索',['living.light种子 → 3跳遍历 → 31节点、91条三元组','保留客厅8台设备；context含normal_living_brightness=37','程序检索，用户偏好整份附带，裁剪粒度比论文粗'], 'data',20)
    arrow(p,'M472 325H515');arrow(p,'M1044 412V449H272V480')
    box(p,32,485,480,165,'⑥ 计划生成',['候选0：brightness=37','候选1：power=true；能执行不等于满足需求'], 'model',19)
    box(p,560,485,480,165,'⑦ 计划选择',['程序检查：两份均合法；Qwen选0','实际理由：符合用户平时喜欢的亮度'], 'check',20)
    box(p,1080,485,488,165,'⑧ 执行与响应',['brightness：30→37；power仍false','color_temp仍4000，其他字段保持'], 'program',20)
    arrow(p,'M512 566H555');arrow(p,'M1040 566H1075')
    text(p,32,702,'候选在副本试执行，仅提交选中计划；未接真实HA，也未接通冲突后重新规划。',20,color=MUTED)
    out.append(export(p,735,'5','5_online','C017在线处理','C017真实分类、检索、两份计划、选优和状态结果，模型与程序职责不混淆。'))

    p=start('⑨ 独立评测：设备动作通过，分类仍然错误', '预期在出题时冻结；评分在执行之后，不向模型反馈标准答案重答。')
    box(p,32,132,470,177,'题目独立预期',['living.light.brightness=37','允许变化：brightness与power','隐藏类别d：上下文依赖'], 'data',20)
    box(p,550,132,500,177,'⑨ 独立比较',['核对状态、允许变化、查询与动作日志','任务通过；实际分类c仍记错误','接口合法不直接等于需求满足'], 'check',20)
    box(p,1098,132,470,177,'⑧ 执行后实际结果',['brightness=37，仅修改此字段','实际分类c；没有其他状态变化','公开规则与独立评分均保留'], 'program',20)
    arrow(p,'M502 220H545');arrow(p,'M1098 220H1055')
    box(p,32,377,740,143,'补充机制探针：改变外部偏好',['同一句话，偏好37改成31／68，预期随资料重算','两次均随偏好改变并通过；2/2不混入正式25题'], 'model',20)
    box(p,820,377,748,143,'正式25题的三组对照',['完整CIDER：16/25；单步RAG：16/25；无图谱：15/25','组件流程跑通，整体性能优势尚未复现'], 'data',20)
    text(p,32,574,'干预只支持本例使用了偏好信息，不证明整个知识图谱或全部模块均有效。',19,color=MUTED)
    out.append(export(p,605,'5','5_grade','C017独立评测','C017执行与分类分开评分，并列正式成绩与另存的偏好干预探针。'))
    return out


def harmony():
    """中文：重排06四图，保留三角色、记忆来源、外围修正与独立评分。"""
    r=json.loads((PROJECT/'harmony_lite_demo/outputs/run_v4/harmony/M01_2/result.json').read_text(encoding='utf-8'))
    assert r['grading']['passed'] and len(r['answer']['trace']['controller']['commands'])==5
    out=[]
    p=start('Harmony：解释事件、规划动作，再转换设备命令', '5页版本；①②③是三种角色，④执行，⑤独立验收在后图展开。')
    box(p,32,140,260,160,'用户消息／传感事件',['家庭目录与现场上下文','明确命令或隐含需求'], 'program',19,22)
    box(p,330,140,375,160,'① Message Handler',['结合短期记忆解释事件','判断紧急度与潜在需求'], 'model',20,23)
    box(p,750,140,375,160,'② Agent',['检查可行性，生成设备计划','或澄清、保存偏好与持久规则'], 'model',20,23)
    box(p,1170,140,398,160,'③ Controller',['模型与规则将计划绑定到设备','生成具体房间、实体的JSON命令'], 'model',19,23)
    for a,b in [(292,325),(705,745),(1125,1165)]:arrow(p,f'M{a} 220H{b}')
    box(p,32,385,1093,160,'共享记忆与家庭资料',['近期交互、设备信息、偏好、持久规则与交互摘要','①②读取记忆；②产生的偏好、规则和摘要供后续消息使用'], 'data',21)
    box(p,1170,385,398,160,'④ 执行与反馈',['家庭平台执行命令、返回状态','本地demo以可重置内存家庭替代'], 'program',19,23)
    arrow(p,'M1370 300V380')
    arrow(p,'M517 385V305',True,True,True)
    arrow(p,'M937 385V305',True,True,True)
    text(p,32,602,'原文使用本地Llama3-8B；本地简版由程序顺序调用同一个Qwen1.7B的三份提示，未训练模型。',20,color=MUTED)
    text(p,32,636,'三种角色共用权重，记忆通过程序组装；具体解码约束与规则绑定属于下文简版实现。',20,color=MUTED)
    out.append(export(p,665,'6','6_arch','论文整体架构','Harmony三角色与共享记忆的整体位置，区分原文职责与本地简版替换。'))

    p=start('M01记忆与规划：上一轮保存37，本轮不再给数值', '对应①Message Handler与②Agent；依据run_v4真实轨迹，不重跑模型。')
    box(p,32,137,470,312,'前一轮：记住37，现在别调灯',['Agent选remember，但仍夹带调灯计划','外围程序按决定阻止设备写入','实际保存：living.brightness=37','灯的当前亮度仍为50','通过包含外围通道约束的作用'], 'data',20,23)
    box(p,550,137,450,180,'① Message Handler',['本轮原句：调到我喜欢的亮度，只改亮度','解释：调整客厅灯亮度','本轮原句没有再次给出数字37'], 'model',19,23)
    box(p,1050,137,518,180,'② Agent',['读取偏好后选择decision=act','room=living，kind=light','field=brightness，value=37 → 交给③'], 'model',20,23)
    arrow(p,'M1000 225H1045')
    box(p,550,385,1018,130,'外部记忆提供37，隐藏评分材料不参与',['程序附带偏好与近期记录；本实现给Handler的记忆范围比论文更宽','pipeline.solve不接收题目ID或expected，独立评分在执行后读取'], 'data',20)
    arrow(p,'M502 420H545',True,True,True)
    arrow(p,'M1309 385V322',True,True,True)
    text(p,32,575,'同一段对话共享状态；不同对话段重置家庭与记忆，避免跨题串用。',20,color=MUTED)
    out.append(export(p,610,'6','6_plan','M01记忆与规划','上一轮记忆门控与当前轮两次模型角色调用，数值37来自外部记忆。'))

    p=start('M01命令修正与执行：原始5条，实际只提交1条', '对应③Controller与④执行；保留原模型错误，明确外围程序的修正边界。')
    box(p,32,112,1536,85,'② Agent交来的唯一计划：客厅灯brightness=37；没有要求操作其他设备',[], 'program',20,24)
    arrow(p,'M272 197V248')
    box(p,32,253,480,220,'③ Controller原始输出',['Qwen真实生成5条命令','其中一条：living.light.brightness=37','额外操作卧室灯、浴室灯、卧室空调、窗帘','原始响应不能算忠实转换'], 'model',19,23)
    box(p,560,253,480,220,'外围程序：规则绑定',['按②的房间、类别、字段和参数唯一找实体','只保留living.light.brightness=37','repaired=true；原始与修正结果分开保存','不读原句／expected，不修正Agent语义'], 'check',19,23)
    box(p,1080,253,488,220,'④ 执行与反馈',['原子提交合法命令，再读模拟家庭状态','brightness：50→37；power仍false','其他设备字段均保持','未连接HA、MQTT或SimuHome'], 'program',20,23)
    arrow(p,'M512 363H555');arrow(p,'M1040 363H1075')
    box(p,32,535,1536,100,'结果归属：Qwen＋外围规则的系统成功',['act才写设备；remember／rule写各自记忆通道。不能说Controller自己一次就答对。'], 'data',21)
    out.append(export(p,665,'6','6_execute','M01命令修正与执行','Controller原始额外动作被外围规则绑定收敛，实际只提交计划中唯一动作。'))

    p=start('⑤ 独立验收与记忆干预：目标37，实际到达了吗', '评分不参与①②③的推理，不把正确参数反馈给模型重试。')
    box(p,32,130,470,177,'题目独立预期',['只设置living.light.brightness=37','其他设备字段不变','同时满足决定与记忆写入约束'], 'data',20)
    box(p,550,130,500,177,'⑤ 独立验收',['精确动作、类型、全部状态及记忆效果','格式、接口、语义分别判断','原始输出与外围修正分开记录'], 'check',20)
    box(p,1098,130,470,177,'④ 模拟执行后实际状态',['客厅brightness=37，power=false','其余设备字段保持；评分通过','成功包含规则绑定修正的作用'], 'program',20)
    arrow(p,'M502 220H545');arrow(p,'M1098 220H1055')
    box(p,32,373,740,145,'保留记忆：M01第二轮',['输入有偏好37与近期记录 → Agent计划37 → 执行后37','独立验收通过'], 'data',20)
    box(p,820,373,748,145,'屏蔽记忆：同一轮',['不提供偏好与近期对话 → Agent计划50 → 执行后50','独立验收失败'], 'check',20)
    text(p,32,571,'三组同题验证：Harmony三模块17/24，直接提示15/24，屏蔽记忆15/24。',20,color=MUTED)
    text(p,32,606,'这是调试后的同题验证，包含结构约束与外围修正，不是原论文性能复现。',19,color=MUTED)
    out.append(export(p,635,'6','6_grade','M01独立验收与干预','独立预期、模拟状态、记忆干预及正式24轮结果的紧凑对照。'))
    return out


def mcp_harmony():
    """中文：将07架构和两段电影夜讲解横向展开，保留讲解设定与未复现边界。"""
    out=[]
    p=start('HARMONY（MCP版）：多模态理解、领域分工与设备工具', '①输入 → ②理解 → ③协调 → ④领域Agent → ⑤MCP工具 → ⑥模拟设备与回执')
    box(p,32,130,270,151,'① 输入与上下文',['文字、语音、图像','设备状态、偏好与历史'], 'program',19,23)
    box(p,350,130,390,151,'② MLLM-C需求理解',['识别意图、融合上下文、拆分任务','保留缺失信息，需要时询问用户'], 'model',19,23)
    box(p,800,130,400,151,'③ OA总控协调',['分派子任务，维护待办与依赖','②③为职责区分，不表示两份模型'], 'model',19,23)
    arrow(p,'M302 205H345');arrow(p,'M740 205H795');arrow(p,'M1200 205H1235')
    box(p,1240,130,328,425,'④ 领域Agent',[], 'program',20,24)
    roles=[(190,'CAA 环境','灯光、温度、窗帘'),(279,'SSA 安全','门状态、监控与安全'),
           (368,'KCA 厨房','库存、菜谱与烹饪'),(457,'EWA 娱乐','电视、媒体与身心需求')]
    for y,title,line in roles:box(p,1257,y,294,85,title,[line],'data',17,21)
    box(p,520,400,680,155,'⑤ MCP工具层',['工具发现、状态查询、动作调用、事件订阅','通过服务端适配SmartThings设备API；规划仍由②③④负责'], 'check',20)
    for y in [228,317,406,495]:arrow(p,f'M1240 {y}H1220V477H1205',head=False)
    arrow(p,'M1220 477H1205')
    box(p,32,400,440,155,'⑥ 模拟设备与回执',['设备服务器维护状态、执行并返回结果','论文评测采用5个Python设备服务器'], 'program',19,23)
    arrow(p,'M520 477H477')
    arrow(p,'M32 477H16V350H545V286',True,True,True)
    text(p,650,350,'回执回到②汇总；③继续协调未完成事项',20,color='#3b8277')
    text(p,32,620,'④的四类领域角色与③OA构成五Agent架构；角色数量不等于固定模型数量或调用次数。',20,color=MUTED)
    text(p,32,656,'这是论文架构梳理，没有运行MCP版复现；不同领域动作按依赖协调，不要求统一串行。',20,color=MUTED)
    out.append(export(p,690,'7','architecture','整体架构','MCP版HARMONY整体角色、领域分支、工具汇合和模拟设备反馈。'))

    p=start('电影夜：先理解与分派，再由领域角色准备工具请求', '对应①—④；题面来自原文Prompt 2，现场状态和30%答复为本文讲解设定。')
    box(p,32,110,1536,102,'① 用户原句与现场上下文',['准备电影夜：调暗灯、启动Netflix；再查前门和门口运动。当前灯60%，电视待机，前门未关，近期无运动。'], 'program',20,24)
    arrow(p,'M257 212V270')
    box(p,32,275,450,180,'② MLLM-C需求理解',['灯光：调暗，但目标亮度缺失','媒体：启动Netflix','安全：查询前门及近期运动记录'], 'model',20,23)
    box(p,540,275,500,180,'③ OA总控协调',['灯光→CAA，媒体→EWA，安全查询→SSA','澄清亮度时仍保留其余待办','没有要求自动关门或锁门'], 'model',20,23)
    arrow(p,'M482 365H535')
    text(p,1090,247,'④ 领域Agent分工',24,True)
    for y,title,line in [(268,'CAA：灯光','询问目标亮度 → 讲解中用户答30%'),
                         (379,'EWA：媒体','检查电视与应用能力，准备开机和Netflix'),
                         (490,'SSA：安全','查询前门和运动记录，不额外关门锁门')]:
        box(p,1090,y,478,90,title,[line],'data',19,22)
    arrow(p,'M1040 365H1063V313H1085')
    arrow(p,'M1063 365V424H1085')
    arrow(p,'M1063 424V535H1085')
    box(p,32,510,1008,95,'到这里形成待办，设备尚未因此改变',['下一张图继续⑤—⑥；30%只用于讲解，不是作者的真实运行日志。'], 'check',21,23)
    out.append(export(p,635,'7','planning','电影夜理解与分派','电影夜需求的理解、协调和三个领域角色分工，明确补充参数属于讲解设定。'))

    p=start('电影夜：MCP调用、设备回执与用户反馈', '对应④的待办、⑤工具调用与⑥模拟设备；全部状态为讲解设定，不是复现实验日志。')
    text(p,32,119,'④ 待办：灯光30%、启动Netflix、查询前门与近期运动',23,True)
    for x,title,lines in [(32,'⑤ CAA调用灯光工具',['设置客厅灯亮度，参数30%','返回执行状态与实际亮度']),
                          (560,'⑤ EWA调用媒体工具',['电视开机、启动Netflix','返回电视与应用运行状态']),
                          (1080,'⑤ SSA调用查询工具',['读取前门状态与指定时段运动','返回当前值和记录时间；不改变门状态'])]:
        box(p,x,159,488,170,title,lines,'check',19,23)
    for x in [276,804,1324]:arrow(p,f'M{x} 329V371H536',head=False)
    arrow(p,'M536 371V410')
    box(p,32,415,1008,155,'⑥ 模拟设备执行，返回可确认的状态',['讲解结果：灯30%，电视已开，Netflix已启动','查询结果：前门仍开着，所查时段没有运动记录','只返回“请求已接收”时继续保留待办，确认实际结果'], 'data',20,24)
    box(p,1090,415,478,155,'结果回到②③',['②汇总用户反馈，③协调剩余待办','不把计划当完成','不把无运动记录解释为门外绝对没人'], 'model',19,23)
    arrow(p,'M1040 492H1085')
    text(p,32,625,'工具采用人类可读操作名：论文未公开完整工具schema；TCR、CA等论文评测与本讲解分开。',19,color=MUTED)
    out.append(export(p,655,'7','execution','电影夜调用与反馈','三个领域的MCP工具调用汇入设备状态，再回到需求理解与总控形成反馈。'))
    return out


def refresh(figures):
    """中文：只更新十一处已有图位和必要指向文字，保留05新图与其他正文。"""
    names={'5':'5_CIDER_本地Qwen4B简版复现.md', '6':'6_Harmony_本地Qwen17B简版复现.md', '7':'7_HARMONY_MCP_论文说明.md'}
    for group,name in names.items():
        path=DOCS/name
        original=path.read_text(encoding='utf-8-sig')
        updated=original
        for figure in figures:
            if figure['group']!=group:continue
            key=figure['key']
            pattern=r'<!-- figure:'+re.escape(key)+r' -->[\s\S]*?<!-- /figure -->'
            if group=='7':
                # 中文：07原文未使用图位标记，按旧SVG主题识别当前引用。
                old_stem={'architecture':'整体架构','planning':'电影夜理解与分派','execution':'电影夜调用与反馈'}[key]
                old=re.findall(r'assets/(7_HARMONY_MCP_'+old_stem+r'_[^\s)]+\.svg)',updated)
                assert len(old)==1,(key,old)
                before=old[0]
                updated=updated.replace(before[:-4]+'_preview.png',figure['png']).replace(before,figure['svg'])
            else:
                assert len(re.findall(pattern,updated))==1,key
                block=(f'<!-- figure:{key} -->\n![{key}紧凑科研图](assets/{figure["png"]})\n\n'
                       f'[打开SVG](assets/{figure["svg"]})\n<!-- /figure -->')
                updated=re.sub(pattern,lambda _:block,updated,count=1)
        updated=updated.replace('图中⑧下方文字标明⑦→⑥的修订能力','论文流程图的图下注明⑦→⑥的修订能力')
        updated=re.sub(r'^最后修改：[^\n]*',f'最后修改：{STAMP}（Asia/Shanghai）',updated,count=1)
        path.write_text(updated,encoding='utf-8')


def main():
    """中文：统一生成、渲染与引用更新；不触发模型、设备或实验数据变更。"""
    figures=cider()+harmony()+mcp_harmony()
    assert len(figures)==11
    refresh(figures)
    for f in figures:print(f'{f["group"]}:{f["key"]} {f["png"]}')


if __name__=='__main__':
    main()
