"""中文：按MiCU图式重画05与06，读取既有轨迹，只生成图和刷新文档图片引用。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import argparse
import json
import re
import cairosvg

ROOT=Path(__file__).resolve().parent
DOCS=ROOT.parent
PROJECT=DOCS.parents[1]
VERSION=datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y%m%d_%H%M%S')
STAMP=datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')


def read(path):
    """中文：只读冻结轨迹，不运行模型，不改变评分或数据。"""
    return json.loads(Path(path).read_text('utf-8'))


def start(height,title,subtitle):
    """中文：采用MiCU式宽幅卡片、大字体与可分支汇合的流程图。"""
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="{height}" viewBox="0 0 1280 {height}">',f'<title>{escape(title)}</title>',
    '<style>text{font-family:"Microsoft YaHei",sans-serif;fill:#20364c}.title{font-size:38px;font-weight:700}.head{font-size:31px;font-weight:700}.body{font-size:29px}.note{font-size:27px;fill:#526982}.flow{stroke:#8297ad;stroke-width:3;fill:none;marker-end:url(#a)}</style>',
    '<defs><marker id="a" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#8297ad"/></marker></defs>',f'<rect width="1280" height="{height}" fill="#f5f7fb"/>',f'<text x="35" y="48" class="title">{escape(title)}</text>',f'<text x="35" y="91" class="note">{escape(subtitle)}</text>']


def text(parts,x,y,value,css='body'):
    """中文：转义文字，避免原始命令或JSON符号破坏SVG。"""
    parts.append(f'<text x="{x}" y="{y}" class="{css}">{escape(value)}</text>')


def box(parts,x,y,w,h,title,lines,color='#eaf1fb'):
    """中文：按内容选择宽框或并列框，内部直接呈现材料、处理和结果。"""
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{color}" stroke="#bdcfe0" stroke-width="2"/>')
    text(parts,x+22,y+47,title,'head')
    for i,line in enumerate(lines):text(parts,x+22,y+96+i*42,line)


def arrow(parts,path):
    """中文：箭头表示实际阶段先后或资料辅助，不代表所有动作强制串行执行。"""
    parts.append(f'<path d="{path}" class="flow"/>')


def export(parts,group,key,description):
    """中文：05使用v3、06使用v2的新时间文件名，保留旧图并生成配套PNG。"""
    prefix='5_CIDER' if group=='5' else '6_Harmony'
    version='v3' if group=='5' else 'v2'
    name=f'{prefix}_{key}_{version}_{VERSION}'
    svg=ROOT/(name+'.svg');png=ROOT/(name+'_preview.png')
    if svg.exists():raise FileExistsError('拒绝覆盖既有图')
    svg.write_text('\n'.join(parts+['</svg>']),encoding='utf-8')
    cairosvg.svg2png(url=str(svg),write_to=str(png),scale=1.5)
    svg.with_suffix('.中文.md').write_text('最后修改：'+STAMP+'（Asia/Shanghai）\n\n# '+prefix+'：'+key+'\n\n'+description+'\n\n图式参照MiCU，采用宽幅递进、资料分支和结果汇合。数值依据既有记录，未触发模型或设备。\n',encoding='utf-8')
    return {'svg':svg.name,'png':png.name}


def cider_figures():
    """中文：05保留①—⑨编号，分别展示论文架构、离线准备、在线处理和独立评分。"""
    r=read(PROJECT/'cider_lite_demo/outputs/run_v2/cider/C017/result.json')
    assert r['pipeline']['selected_index']==0 and r['grading']['passed']
    figs={}
    p=start(1380,'CIDER整体架构：先建知识，再解析、规划、检查与执行','①—③离线准备；④—⑧在线处理；⑨独立评分放在后面的专图。')
    box(p,35,120,1210,150,'① 家庭资料：设备、能力、状态、用户偏好与已有自动化',[
        '从家庭服务取得环境资料，为本体知识和在线推理提供依据。',
        '用户当前请求与现场上下文随后进入④；测试答案不进入在线流程。'])
    arrow(p,'M320 270V307')
    box(p,35,320,570,180,'② 云端知识构建',[
        '补充设备关系和协同、冲突规则。',
        '将家庭事实组织成本体知识。'],'#eeeefa')
    box(p,675,320,570,180,'③ 本体知识图谱',[
        '保存家庭、偏好、状态和规则。',
        '为后续消解、检索和校验供资料。'],'#edf6f1')
    arrow(p,'M605 410H660');arrow(p,'M960 500V525H320V552')
    box(p,35,565,570,180,'④ 本地模型解释意图',[
        '填语义模板，路由五类指令。',
        '结合上下文澄清目标和参数。'],'#eeeefa')
    box(p,675,565,570,180,'⑤ 检索任务相关知识',[
        '取得设备、偏好及适用规则。',
        '向规划提供相关子图与上下文。'],'#edf6f1')
    arrow(p,'M605 655H660');arrow(p,'M960 745V775H320V802')
    box(p,35,815,570,195,'⑥ 生成计划候选',[
        '结合设备能力与外部知识规划。',
        '形成必需计划或候选计划。'],'#eeeefa')
    box(p,675,815,570,195,'⑦ 检查、比较与选优',[
        '检查接口与计划冲突。',
        '评价合法候选，选择执行方案。'],'#fff3e7')
    arrow(p,'M605 912H660');arrow(p,'M960 1010V1040H640V1068')
    box(p,35,1080,1210,170,'⑧ 设备执行与状态反馈',[
        '提交选中计划，将设备状态反馈到家庭知识和后续处理。',
        '论文描述冲突后⑦→⑥修订；本次简版没有接通这条修订回路。'],'#eaf5fa')
    text(p,35,1300,'原论文：云端Gemini 2.5 Flash、本地Gemma-3-12B；下文再替换为本机简版。','note')
    text(p,35,1345,'这张图画论文设计；RDF、Qwen4B和模拟执行器属于后面实例中的实现选择。','note')
    figs['5_arch']=export(p,'5','论文整体架构','论文架构独立于本机替换组件，①—⑧为主流程，冲突修订与知识维护的简化另行标明。')

    p=start(1000,'C017离线准备：37来自家庭档案，DeepSeek补关系和规则','本图对应①—③；题目与独立预期另行冻结，未混入在线输入。')
    box(p,35,120,1210,200,'① 固定家庭资料：4房间、15设备，客厅灯当前亮度30',[
        '目标设备living.light：power=false，brightness=30，color_temp=4000。',
        '人工用户档案：normal_living_brightness=37。',
        '本例需求：客厅灯调成我平时喜欢的亮度。'])
    arrow(p,'M320 320V362')
    box(p,35,375,570,240,'② DeepSeek辅助建知识',[
        '发现设备之间的协同与冲突。',
        '生成受限规则，再做离线审阅。',
        '本轮登记3条禁止、3条推荐。',
        '偏好37并非DeepSeek猜出的。'],'#eeeefa')
    box(p,675,375,570,240,'③ RDFLib保存家庭知识',[
        '实体、房间、状态、偏好、规则。',
        '本例完整图有134条三元组。',
        '使用受限JSON规则解释器，',
        '未实现完整OWL/SWRL工具链。'],'#edf6f1')
    arrow(p,'M605 495H660');arrow(p,'M960 615V655H640V683')
    box(p,35,695,1210,180,'资料准备完成，后续④—⑧只调用本地Qwen4B',[
        '独立测试：五类各5题，共25题；DeepSeek改写与复核，预期由程序规格冻结。',
        '同一家庭资料供三组对照使用；在线请求不含隐藏类别和标准答案。'],'#eaf5fa')
    text(p,35,945,'真实数据与离线调用保留在cider_lite_demo；本次只重画说明，不重新生成数据。','note')
    figs['5_prepare']=export(p,'5','C017离线准备','对应①家庭资料、②DeepSeek关系与规则、③RDF图，37来自人工档案。')

    p=start(1380,'C017在线处理：按偏好检索，生成两份候选，再选亮度37','本图对应④—⑧；分类为c是模型实际错误，最终状态通过并不消除该错误。')
    box(p,35,120,1210,170,'④ Qwen填写模板，程序映射路径：本题实际被路由为c',[
        '识别到room=living、target_types=[light]，同时填了goal_driven=true。',
        '模型仍能继续处理“平时喜欢”的要求；类别的对错留到⑨单独评判。'])
    arrow(p,'M640 290V332')
    box(p,35,345,1210,180,'⑤ 宿主检索：从living.light种子出发，遍历3跳并限制客厅',[
        '访问31节点、遍历91条三元组；保留8个客厅设备。',
        '材料附带normal_living_brightness=37；用户偏好整份附带，裁剪比论文粗。'],'#edf6f1')
    arrow(p,'M320 525V567')
    box(p,35,580,570,250,'⑥ Qwen生成两份候选',[
        '候选0：设置客厅灯brightness=37。',
        '候选1：只把客厅灯power设true。',
        '两个候选都在公开设备能力内，',
        '能执行不等于都满足本题。'],'#eeeefa')
    box(p,675,580,570,250,'⑦ 程序检查后，Qwen选优',[
        '两份候选都过接口与禁止规则。',
        'selected_index=0。',
        '实际理由：符合用户平时',
        '喜欢的亮度设置。'],'#fff3e7')
    arrow(p,'M605 705H660');arrow(p,'M960 830V870H640V897')
    box(p,35,910,1210,200,'⑧ 只提交候选0，读取模拟家庭执行后的状态',[
        'living.light.brightness：30 → 37；power仍为false，color_temp仍为4000。',
        '其他字段无变化；未选候选只在隔离副本试运行，不污染已提交状态。',
        '这里没有接真实HA或SmartThings，也没有模拟温度、光照的物理演化。'],'#eaf5fa')
    text(p,35,1185,'对照：单步RAG同题也得到37；无图谱组没有偏好资料，实际给出70。','body')
    text(p,35,1245,'当前简版缺少独立多步意图消解、逐设备草稿组合和冲突后的重新规划。','note')
    text(p,35,1300,'发生候选全部被拒绝时，当前代码停止；它不具备上张论文图中的完整修订回路。','note')
    figs['5_online']=export(p,'5','C017在线处理','对应④模板与错误类别c、⑤检索、⑥两候选、⑦选0、⑧亮度30变37，完整真实轨迹不改写。')

    p=start(1000,'⑨独立评测：动作结果和类别结果分开判断','标准答案在出题时冻结；评分发生在执行之后，不把答案回传给模型。')
    box(p,35,120,570,230,'题目独立预期',[
        'living.light.brightness=37。',
        '允许变化：brightness及power。',
        '隐藏类别d：上下文依赖。'],'#eaf1fb')
    box(p,675,120,570,230,'⑧执行后实际结果',[
        'brightness=37，仅改这个字段。',
        '实际分类为c。',
        '没有额外状态变化或规则违规。'],'#edf6f1')
    arrow(p,'M320 350V390H640V420');arrow(p,'M960 350V390H640V420')
    box(p,35,435,1210,155,'⑨ 任务通过，分类仍记错误',[
        '程序比较状态谓词、允许变化、查询和动作日志；格式合法不能直接算题目通过。',
        '三组使用同一评分契约，无图谱组事后也受共同规则约束。'],'#eaf5fa')
    arrow(p,'M640 590V632')
    box(p,35,645,1210,190,'另做偏好干预：原句不变，只改外部资料',[
        '偏好37分别改为31、68，独立预期随资料重算；模型两次都跟随改变并通过。',
        '2/2机制探针另存，不混入正式25题分母；不据此推断整个知识图谱都有效。'],'#eeeefa')
    text(p,35,915,'完整CIDER16/25；单步RAG16/25；无图谱15/25。总体性能优势尚未复现。','body')
    figs['5_grade']=export(p,'5','C017独立评测','独立评分⑨将分类与设备执行分开；偏好干预为另存探针，保留正式分母。')
    return figs


def harmony_figures():
    """中文：06沿用①Handler②Agent③Controller④执行⑤评分，突出记忆和宿主修正。"""
    r=read(PROJECT/'harmony_lite_demo/outputs/run_v4/harmony/M01_2/result.json')
    first=read(PROJECT/'harmony_lite_demo/outputs/run_v4/harmony/M01_1/result.json')
    assert r['grading']['passed'] and len(r['answer']['trace']['controller']['commands'])==5
    figs={}
    p=start(1300,'Harmony整体架构：理解事件，规划动作，转换为设备命令','①②③为论文三个角色；④交给家庭平台执行，⑤独立评分在本次实例后单列。')
    box(p,35,120,1210,155,'输入：用户消息或传感器事件，以及家庭当前上下文',[
        '需求可以明确，也可以要结合近期交互、设备状态和偏好才能理解。',
        '原论文使用本地Llama3-8B，主要依靠结构化提示、记忆与规则后处理。'])
    arrow(p,'M410 275V315')
    box(p,35,330,740,200,'① Message Handler：解释发生了什么',[
        '结合共享短期记忆判断紧急度和潜在需求。',
        '把对现实活动的解释交给②，不在这里执行动作。'],'#eeeefa')
    box(p,825,330,420,200,'共享记忆与家庭资料',[
        '近期交互、长期记忆、',
        '设备信息和持久规则。',
        '供①②处理后续消息。'],'#edf6f1')
    arrow(p,'M825 415H792');arrow(p,'M410 530V575')
    box(p,35,590,1210,190,'② Agent：结合上下文与记忆决定怎样处理',[
        '检查可行性，生成设备计划；信息不足可澄清，也可保存偏好或持久规则。',
        '需要动作时交③转换；记忆资料继续服务后续交互。'],'#eaf5fa')
    arrow(p,'M410 780V825')
    box(p,35,840,740,180,'③ Controller：模型与规则共同转换',[
        '将Agent计划绑定为具体房间与设备的JSON命令。',
        '转换应忠实保留计划的目标和参数。'],'#fff3e7')
    box(p,825,840,420,180,'保存与更新记忆',[
        '偏好、规则、交互摘要。',
        '后续消息再读取使用。'],'#edf6f1')
    arrow(p,'M1035 780V825');arrow(p,'M410 1020V1065')
    box(p,35,1080,1210,155,'④ 交给家庭平台执行，返回结果并供后续交互使用',[
        '原论文连接家庭平台；本次简版以可重置的内存家庭执行器替代。',
        '下面实例中由宿主固定顺序调用同一个Qwen1.7B，未训练新模型。'],'#eaf5fa')
    text(p,35,1280,'本图是论文职责与本次执行边界；具体JSON约束、记忆结构和修正均在实例中说明。','note')
    figs['6_arch']=export(p,'6','论文整体架构','论文三角色合并为整体图，记忆作为侧边资料，执行与后续交互连成流程。')

    p=start(1060,'M01：上一轮保存37，这一轮只说“按我喜欢的亮度”','本图对应记忆准备及①②；全部内容来自run_v4真实轨迹，不重跑模型。')
    box(p,35,120,1210,210,'前一轮输入：记住我喜欢客厅亮度37，现在别调灯',[
        'Agent选择remember，却仍夹带调亮度计划；宿主按决定阻止设备写入。',
        '实际保存preferences：living.brightness=37；灯亮度仍为50。',
        '模型原始计划并不完全正确，此处通过包括宿主通道约束的作用。'],'#edf6f1')
    arrow(p,'M320 330V370')
    box(p,35,385,570,250,'① Handler解释当前消息',[
        '消息节选：调到我喜欢的亮度，',
        '只改亮度。',
        '解释：用户要求调整客厅灯亮度。',
        '当前原句未再次提供数字37。'],'#eeeefa')
    box(p,675,385,570,250,'② Agent读取偏好并规划',[
        'decision=act，room=living。',
        'kind=light，field=brightness。',
        'value=37。',
        '计划随后交给③Controller。'],'#eaf5fa')
    arrow(p,'M605 497H660');arrow(p,'M960 635V660H640V685')
    box(p,35,700,1210,190,'参数37来自外部上下文，不是权重训练或隐藏标准答案',[
        '输入包含已存偏好与近期记录；本实现给Handler的记忆范围比论文更宽。',
        'pipeline.solve不接收题目ID和expected；评分材料等执行结束才读取。'],'#eaf1fb')
    text(p,35,970,'这段对话共享状态；每段独立对话重新初始化家庭与记忆，避免跨题串用。','body')
    figs['6_plan']=export(p,'6','M01记忆与规划','上一轮记忆写入包含宿主门控，当前轮①Handler解释、②Agent输出37，均依据真实记录。')

    p=start(1170,'M01：Controller原始输出多了动作，宿主按计划修正后执行','本图对应③④，明确区分模型原始命令、规则绑定结果和模拟家庭实际状态。')
    box(p,35,120,1210,155,'②传来的唯一设备计划：客厅灯brightness=37',[
        'room=living、kind=light、field=brightness、value=37。',
        'Agent没有要求操作其他房间、空调或窗帘。'])
    arrow(p,'M640 275V320')
    box(p,35,335,1210,200,'③ Controller真实调用Qwen，却输出了5条命令',[
        '正确的一条：living.light.brightness=37。',
        '另外夹带：卧室灯、浴室灯、卧室空调和客厅窗帘的操作。',
        '这些是原始响应中的额外动作，不能视为忠实转换。'],'#fff3e7')
    arrow(p,'M640 535V580')
    box(p,35,595,1210,190,'宿主规则绑定：按②的房间、类别和参数唯一查找实体',[
        '只保留living.light的brightness=37；原始命令与绑定结果分别保存。',
        '本例repaired=true；规则不读原句与expected，不替Agent修正错误语义。'],'#eeeefa')
    arrow(p,'M640 785V830')
    box(p,35,845,1210,200,'④ 原子提交合法命令，再读取模拟家庭状态',[
        'brightness：50 → 37；power仍为false，其余设备字段均不变。',
        '这一轮act才进入设备通道；remember、rule等走各自记忆通道。',
        '未连接HA、MQTT或SimuHome，结果统一称模拟家庭执行后设备状态。'],'#eaf5fa')
    text(p,35,1115,'这个成功属于Qwen＋宿主规则的系统结果，不能说Controller自己一次就答对。','body')
    figs['6_execute']=export(p,'6','M01命令修正与执行','③原始五条命令被规则绑定收敛为②唯一计划，再④执行，明确宿主修正边界。')

    p=start(1070,'⑤独立验收与记忆干预：预期37，实际是否真的到37','预期在出题时确定；这一层评分不参与①②③的推理，也不反馈错误答案重试。')
    box(p,35,120,570,210,'题目独立预期',[
        '只设置living.light.brightness=37。',
        '其余设备字段保持原值。',
        '还要满足决定和记忆写入约束。'])
    box(p,675,120,570,210,'④模拟执行后实际状态',[
        '客厅brightness=37。',
        'power=false，其余字段未改。',
        '本例评分通过。'],'#edf6f1')
    arrow(p,'M320 330V370H640V405');arrow(p,'M960 330V370H640V405')
    box(p,35,420,1210,155,'⑤ 比较精确动作、类型、全部设备状态和记忆效果',[
        '格式合法、设备接口合法、语义满足需求分开判断；模型输出与宿主修正也分开记。',
        '每轮只作答一次，失败不把正确参数回传给模型。'],'#eaf5fa')
    arrow(p,'M640 575V620')
    box(p,35,635,570,235,'保留记忆：M01第二轮',[
        '输入含偏好37和近期上下文。',
        'Agent计划值为37，执行后37。',
        '评分通过。'],'#edf6f1')
    box(p,675,635,570,235,'屏蔽记忆：同一轮',[
        '输入不含偏好和近期对话。',
        'Agent计划值为50，执行后50。',
        '评分失败。'],'#fff3e7')
    text(p,35,945,'三组最终同题验证：三模块17/24；直接提示15/24；屏蔽记忆15/24。','body')
    text(p,35,1000,'这是调试后的同题验证，包含结构约束和宿主修正，不是论文性能复现。','note')
    figs['6_grade']=export(p,'6','M01独立验收与干预','⑤独立验收与有无记忆的真实结果并列；正式24轮分母及同题开发边界保留。')
    return figs


def refresh(doc,figures,group):
    """中文：只刷新标记位置的图和修改时间，不覆写正文、实验分数或原始输出节选。"""
    if not doc.exists():return
    s=doc.read_text('utf-8')
    for key,item in figures.items():
        if not key.startswith(group+'_'):continue
        pattern=r'<!-- figure:'+re.escape(key)+r' -->[\s\S]*?<!-- /figure -->'
        if not re.search(pattern,s):continue
        block=f'<!-- figure:{key} -->\n![{key}流程图](assets/{item["png"]})\n\n[打开SVG](assets/{item["svg"]})\n<!-- /figure -->'
        s=re.sub(pattern,lambda _:block,s)
    s=re.sub(r'^最后修改：.*','最后修改：'+STAMP+'（Asia/Shanghai）',s,count=1)
    doc.write_text(s,encoding='utf-8')


def generate(only='all'):
    """中文：按参数只画05、06或两者，同时保存带说明的清单并更新已有图位。"""
    figures={}
    if only in ['all','5']:figures.update(cider_figures())
    if only in ['all','6']:figures.update(harmony_figures())
    manifest=ROOT/(f'5_6_配图清单_{only}_{VERSION}.json');body=json.dumps(figures,ensure_ascii=False,indent=2)
    manifest.write_text(body,encoding='utf-8')
    manifest.with_suffix('.中文.md').write_text('最后修改：'+STAMP+'（Asia/Shanghai）\n\n# 05与06配图清单\n\n```json\n'+body+'\n```\n',encoding='utf-8')
    refresh(DOCS/'5_CIDER_本地Qwen4B简版复现.md',figures,'5')
    refresh(DOCS/'6_Harmony_本地Qwen17B简版复现.md',figures,'6')
    print(json.dumps(figures,ensure_ascii=False))
    return figures


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--only',choices=['all','5','6'],default='all')
    generate(parser.parse_args().only)
