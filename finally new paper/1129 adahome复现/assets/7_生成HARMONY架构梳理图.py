"""中文：参照MiCU的宽幅递进、分支与汇合图式，梳理MCP版HARMONY而不运行复现。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import json
import cairosvg

ROOT = Path(__file__).resolve().parent
NOW = datetime.now(ZoneInfo('Asia/Shanghai'))
VERSION = NOW.strftime('%Y%m%d_%H%M%S')
STAMP = NOW.strftime('%Y-%m-%d %H:%M')


def start(height, title, subtitle):
    """中文：沿用MiCU浅色卡片样式，正文保持大字号，允许按内容设置卡片宽高。"""
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="{height}" viewBox="0 0 1280 {height}">',
            f'<title>{escape(title)}</title>',
            '<style>text{font-family:"Microsoft YaHei",sans-serif;fill:#20364c}.title{font-size:38px;font-weight:700}.head{font-size:31px;font-weight:700}.body{font-size:29px}.note{font-size:27px;fill:#526982}.flow{stroke:#8297ad;stroke-width:3;fill:none;marker-end:url(#a)}</style>',
            '<defs><marker id="a" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#8297ad"/></marker></defs>',
            f'<rect width="1280" height="{height}" fill="#f5f7fb"/>',
            f'<text x="35" y="48" class="title">{escape(title)}</text>',
            f'<text x="35" y="91" class="note">{escape(subtitle)}</text>']


def label(parts, x, y, value, style='body'):
    """中文：转义文字，避免任务表达中的比较符号或特殊字符破坏SVG。"""
    parts.append(f'<text x="{x}" y="{y}" class="{style}">{escape(value)}</text>')


def box(parts, x, y, width, height, heading, lines, color='#eaf1fb'):
    """中文：卡片内展示具体材料和去向，分行按可读宽度人工编排。"""
    parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="16" fill="{color}" stroke="#bdcfe0" stroke-width="2"/>')
    label(parts,x+22,y+47,heading,'head')
    for i,line in enumerate(lines):
        label(parts,x+22,y+99+i*43,line)


def arrow(parts, path):
    """中文：箭头依照语义先后与任务分支连接，不强制把所有设备动作串行化。"""
    parts.append(f'<path d="{path}" class="flow"/>')


def export(parts, stem, description):
    """中文：改图一律写新v2时间版本，同时输出PNG和同名中文说明。"""
    name=f'7_HARMONY_MCP_{stem}_v2_{VERSION}'
    svg=ROOT/(name+'.svg');png=ROOT/(name+'_preview.png')
    if svg.exists():
        raise FileExistsError('不覆盖已存在图文件')
    svg.write_text('\n'.join(parts+['</svg>']),encoding='utf-8')
    cairosvg.svg2png(url=str(svg),write_to=str(png),scale=1.5)
    svg.with_suffix('.中文.md').write_text('最后修改：'+STAMP+'（Asia/Shanghai）\n\n# 7 HARMONY：'+stem+'\n\n'+description+'\n\n参照MiCU采用宽幅卡片、流程递进与分支汇合。①—⑥为统一阅读编号，实例数字为讲解设定；没有运行模型或设备。\n',encoding='utf-8')
    return {'svg':svg.name,'png':png.name}


def main():
    """中文：一张整体架构、两张分段实例，替换旧版六宫格与三块式图。"""
    figures={}
    p=start(1330,'整体架构：模型理解需求，领域Agent通过MCP操作设备','①输入 → ②理解 → ③分派 → ④领域处理 → ⑤工具调用 → ⑥设备与回执')
    box(p,35,120,1210,155,'① 输入与上下文：用户表达和家庭现场资料',[
        '文字、语音、图像，以及设备目录、传感器状态、用户偏好和交互历史。',
        '资料来自用户或设备接口；论文未公开完整的图像、音频评测素材。'])
    arrow(p,'M330 275V322')
    box(p,35,335,570,205,'② MLLM-C：解释需求',[
        '结合上下文识别意图与目标。',
        '形成子任务，保留缺失信息。',
        '需要澄清时继续向用户询问。'],'#eeeefa')
    box(p,675,335,570,205,'③ OA总控：分派与协调',[
        '将子任务交给适合的领域角色。',
        '维护待办，协调依赖与任务切换。',
        '②③是职责区分，非模型数量。'],'#eaf5fa')
    arrow(p,'M605 438H660')
    p.append('<path d="M960 540V560H20V615H640" stroke="#8297ad" stroke-width="3" fill="none"/>')
    label(p,35,600,'④ 领域Agent：按照任务分工；资源与维护作为辅助功能','head')
    for x in [178,486,794,1102]:
        arrow(p,f'M640 615H{x}V635')
    specs=[(35,'CAA 环境',['灯光、温度、窗帘','形成环境操作请求']),
           (343,'SSA 安全',['门状态、监控等','安全查询或动作']),
           (651,'KCA 厨房',['库存、菜谱、烹饪','形成厨房任务请求']),
           (959,'EWA 娱乐',['电视、媒体等','形成媒体控制请求'])]
    for x,heading,lines in specs:
        box(p,x,650,286,185,heading,lines,'#edf6f1')
    for x in [178,486,794,1102]:
        p.append(f'<path d="M{x} 835V865H640" stroke="#8297ad" stroke-width="3" fill="none"/>')
    arrow(p,'M640 865V898')
    box(p,35,910,1210,155,'⑤ MCP工具层：领域Agent发请求，服务端适配设备能力',[
        '统一提供工具发现、状态查询、动作调用和事件订阅，转接具体设备API。',
        'MCP负责工具交互；需求理解和任务规划仍在②③④中完成。'],'#fff3e7')
    arrow(p,'M640 1065V1105')
    box(p,35,1120,1210,155,'⑥ 模拟设备执行、维护状态，并返回查询结果或执行回执',[
        '结果回到②汇总成用户反馈；若仍有待办，由③继续协调。',
        '论文实际评测采用5个Python设备服务器；架构图不代表物理设备已部署。'],'#eaf5fa')
    label(p,35,1315,'架构依据原文§III及图1—4；①—⑥沿用于后面的同一个电影夜例子。','note')
    figures['architecture']=export(p,'整体架构','整体架构按输入、理解、总控、领域分支、工具汇合、设备反馈递进。')

    p=start(1100,'理解与分派：同一条电影夜需求怎样交给三个角色','本图对应①—④；题面来自论文Prompt 2，具体现场状态为本文讲解设定。')
    box(p,35,120,1210,205,'① 读入本轮原句，并结合当前设备资料',[
        '用户：准备电影夜，调暗灯并启动Netflix；等等，再查查前门与门口运动。',
        '讲解条件：灯亮度60%，电视待机；前门未关，近期没有运动记录。',
        '用户没有说调到多少，也没有要求系统自行关门或锁门。'])
    arrow(p,'M320 325V370')
    box(p,35,385,570,225,'② MLLM-C拆出目标与缺项',[
        '灯光：要调暗，目标亮度未给。',
        '媒体：要启动Netflix。',
        '安全：查询前门与运动记录。'],'#eeeefa')
    box(p,675,385,570,225,'③ OA分派任务并保留待办',[
        '灯光 → CAA；媒体 → EWA。',
        '前门与运动查询 → SSA。',
        '澄清亮度时仍保留其他任务。'],'#eaf5fa')
    arrow(p,'M605 497H660')
    p.append('<path d="M960 610V640H20V700H640" stroke="#8297ad" stroke-width="3" fill="none"/>')
    label(p,35,682,'④ 三个角色分别处理：澄清参数、准备动作、发起只读查询','head')
    for x in [225,640,1055]:arrow(p,f'M640 700H{x}V723')
    box(p,35,738,380,220,'④ CAA：处理灯光',[
        '询问期望亮度。',
        '讲解中用户答：30%。',
        '准备设置客厅灯亮度。'],'#edf6f1')
    box(p,450,738,380,220,'④ EWA：处理电视',[
        '检查电视与应用能力。',
        '准备开机、启动Netflix。',
        '保留未完成的媒体任务。'],'#edf6f1')
    box(p,865,738,380,220,'④ SSA：检查安全',[
        '查询前门和近期运动。',
        '不额外关门、锁门。',
        '结果要保留查询时间。'],'#edf6f1')
    label(p,35,1025,'到这里形成待调用的任务，设备还没有因此改变；下一张图继续⑤—⑥。','body')
    label(p,35,1070,'30%的补充答复仅为讲解所设，没有声称这是作者的真实交互记录。','note')
    figures['planning']=export(p,'电影夜理解与分派','复用①—④阅读编号，宽幅输入后分开解释与调度，再展开三个领域分支。')

    p=start(1190,'调用与反馈：从角色任务到设备状态，再回到用户','本图继续⑤—⑥；所有状态与回执均为讲解设定，不是模型运行日志。')
    box(p,35,120,1210,160,'④ 传来的待办：灯光30%、启动Netflix、查询前门与运动',[
        'CAA、EWA、SSA各自作为MCP客户端发起工具请求。',
        '以下写人类可读的操作名；论文没有公开这些完整工具schema。'])
    for x in [225,640,1055]:arrow(p,f'M640 280V310H{x}V340')
    box(p,35,355,380,230,'⑤ CAA调用灯光工具',[
        '操作：设置客厅灯亮度。',
        '参数：用户确认的30%。',
        '返回：执行状态与亮度。'],'#fff3e7')
    box(p,450,355,380,230,'⑤ EWA调用媒体工具',[
        '操作：开机、启动应用。',
        '参数：电视、Netflix。',
        '返回：电视与应用状态。'],'#fff3e7')
    box(p,865,355,380,230,'⑤ SSA调用查询工具',[
        '操作：读门状态与运动。',
        '参数：前门、查询时段。',
        '返回：当前值和记录时间。'],'#fff3e7')
    for x in [225,640,1055]:p.append(f'<path d="M{x} 585V620H640" stroke="#8297ad" stroke-width="3" fill="none"/>')
    arrow(p,'M640 620V655')
    box(p,35,670,1210,205,'⑥ 模拟设备处理请求，返回可确认的实际结果',[
        '本例假定：灯亮度变为30%；电视已开，Netflix已启动。',
        '查询返回：前门仍开着，所查时段没有运动记录；查询不改变门状态。',
        '若只返回“请求已接收”，就保留待办，继续确认实际执行结果。'],'#edf6f1')
    arrow(p,'M640 875V920')
    box(p,35,935,1210,165,'返回②汇总答复，由③继续处理未完成事项',[
        '告诉用户灯光与Netflix的执行结果，并报告“前门未关、所查时段无运动”。',
        '不把计划当完成，不把“没有运动记录”扩大为“门外绝对没人”。'],'#eaf5fa')
    label(p,35,1155,'这是论文执行流程的讲解；后面的TCR、CA等研究评测另行说明。','note')
    figures['execution']=export(p,'电影夜调用与反馈','复用⑤—⑥，三个MCP调用分支汇入设备状态与回执，最后回到②③形成闭环。')
    manifest=ROOT/('7_HARMONY_MCP_配图清单_v2_'+VERSION+'.json')
    body=json.dumps(figures,ensure_ascii=False,indent=2)
    manifest.write_text(body,encoding='utf-8')
    manifest.with_suffix('.中文.md').write_text('最后修改：'+STAMP+'（Asia/Shanghai）\n\n# 7 HARMONY v2配图清单\n\n```json\n'+body+'\n```\n',encoding='utf-8')
    print(body)


if __name__=='__main__':
    main()
