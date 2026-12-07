"""中文：依据官方源码生成SAGE核心架构总览，区分LLM决策、宿主工具和后台事件回路。"""
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from html import escape
import cairosvg

DEST=Path(__file__).resolve().parents[2]/'finally new paper/1129 adahome复现/assets'
PARTS=[]


def text(x,y,content,size=34,color='#26364b',weight=500,anchor='middle'):
    """中文：统一大字号和中文字体，所有可见文字保留为SVG可选择文本。"""
    PARTS.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(content)}</text>')


def card(x,y,w,h,title,lines,fill='#ffffff',color='#234878'):
    """中文：画单个职责框，内部只标职责和主要资源，具体执行算例由正文解释。"""
    PARTS.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}" stroke="{color}" stroke-opacity=".22" stroke-width="2"/>')
    text(x+w/2,y+48,title,36,color,700)
    for index,line in enumerate(lines):
        text(x+w/2,y+99+index*46,line,32,color)


def arrow(path,dashed=False,color='#50667f'):
    """中文：实线表示请求或结果传递，虚线专用于条件命中后宿主再次唤醒Agent。"""
    dash=' stroke-dasharray="13 9"' if dashed else ''
    PARTS.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="4" stroke-linejoin="round"{dash} marker-end="url(#arrow)"/>')


def detail_diagrams(tag):
    """中文：同步细节图的模块编号，使设备内CLIP、后台监控与独立评分在全文含义一致。"""
    specs={
        'CLIP':[('输入','空间描述','N张候选设备照片','来自原版设备库'),('③a CLIP消歧','比较图文向量','ViT-B-32原权重','本机CPU实际计算'),('输出','一个设备ID','交回③设备子Agent','再调用控制接口')],
        '条件监控':[('输入','④生成、⑤登记的函数','模拟设备当前状态','来自共享SQLite'),('⑥ 后台监控','原版转换判断','False → True时通知','后台每10秒轮询'),('输出','用户与后续动作','经宿主重新交给①','继续选择控制工具')],
        '评分':[('输入','原题独立预期','执行后的实际状态','来自原版测试函数'),('独立评分程序','核对指定关键状态','或核对返回内容','评分不反馈给Agent'),('输出','通过或失败','保存状态与原轨迹','计入固定14题分母')],
    }
    for name,cards in specs.items():
        parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="270" viewBox="0 0 1320 270">','<rect width="1320" height="270" fill="white"/>']
        for i,(title,*lines) in enumerate(cards):
            x=8+i*447
            fill,ink=[('#eaf2ff','#1f4c89'),('#e8f6f0','#14543d'),('#fff1dc','#784610')][i]
            parts.append(f'<rect x="{x}" y="8" width="410" height="254" rx="18" fill="{fill}"/>')
            for j,line in enumerate([title]+lines):
                parts.append(f'<text x="{x+205}" y="{61+j*57}" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="36" font-weight="{700 if j==0 else 500}" fill="{ink}">{escape(line)}</text>')
            if i<2:
                parts.append(f'<path d="M {x+416} 135 h 24 m -9 -9 l 9 9 -9 9" fill="none" stroke="#506177" stroke-width="5"/>')
        parts.append('</svg>')
        path=DEST/f'4_{name}_{tag}.svg'
        path.write_text('\n'.join(parts),encoding='utf-8')
        preview=path.with_name(path.stem+'_preview.png')
        cairosvg.svg2png(url=str(path),write_to=str(preview))
        print(preview.name)


def main():
    """中文：输出新版本SVG和同名PNG，既有实验数据及旧图均不改写。"""
    PARTS.extend(['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="930" viewBox="0 0 1600 930">',
                  '<title>SAGE官方源码核心架构：主Agent、工具与后台条件回路</title>',
                  '<desc>左为请求和可查询资料，中间为SAGE主Agent及四组工具，右为最终回答、设备接口和后台监控。虚线将条件事件经宿主重新交回主Agent。</desc>',
                  '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="3" markerHeight="3" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10Z" fill="#50667f"/></marker></defs>',
                  '<g font-family="Microsoft YaHei, sans-serif"><rect width="1600" height="930" fill="white"/>'])
    # 中文：总览维持左输入、中架构、右输出三列；本图只展开一层工具职责。
    for x,w,fill in [(10,300,'#eef3fa'),(350,900,'#eff7f3'),(1290,300,'#fff4e4')]:
        PARTS.append(f'<rect x="{x}" y="70" width="{w}" height="730" rx="20" fill="{fill}"/>')
    text(160,45,'请求与可查资料',36,'#234878',700)
    text(800,45,'原版 SAGE 动态调度',40,'#20513d',700)
    text(1440,45,'回答与环境执行',36,'#794819',700)
    card(24,110,272,200,'用户请求',['打开床边灯','或注册条件任务'])
    card(24,375,272,360,'供工具查询',['设备清单与能力','用户档案与历史','设备照片','API文档','按需读取资料'])
    card(390,110,820,150,'① SAGE主Agent（LLM）',['选择工具，依据观察继续或结束'], '#d7edde','#20513d')
    arrow('M 300 185 H 382')
    arrow('M 640 266 V 340')
    arrow('M 960 340 V 266')
    text(540,310,'调用工具',32,'#20513d')
    text(1063,310,'返回观察',32,'#20513d')
    PARTS.append('<rect x="390" y="350" width="820" height="405" rx="18" fill="#e0efe6"/>')
    card(405,366,390,175,'② 用户偏好工具',['MiniLM检索用户历史','LLM结合档案解释'])
    card(805,366,390,175,'③ 设备子Agent',['LLM调度，含API规划','文档／CLIP／属性／命令'])
    card(405,555,390,175,'④ 条件子Agent',['LLM查文档、写函数试跑','返回函数名与当前真假'])
    card(805,555,390,175,'⑤ 条件注册（程序）',['函数＋触发值＋后续动作','交给后台监控'])
    card(1304,110,272,200,'最终回答',['交回用户','可报告任务已注册'], '#fffdf8','#794819')
    arrow('M 1216 185 H 1296')
    card(1304,366,272,175,'设备接口',['SmartThings','读状态／发命令'], '#fffdf8','#794819')
    arrow('M 1216 420 H 1296')
    arrow('M 1298 495 H 1216')
    card(1304,585,272,175,'⑥ 后台监控',['周期执行条件函数','状态转换时发通知'], '#fffdf8','#794819')
    arrow('M 1216 650 H 1296')
    # 中文：后台只发送事件，入口宿主负责读取事件并重新调用主Agent，不能画成直接开灯。
    arrow('M 1440 768 V 844 H 330 V 245 H 382',True)
    text(800,900,'虚线：条件命中 → 宿主取回后续动作 → 再次调用①',34,'#50667f',600)
    PARTS.append('</g></svg>')
    DEST.mkdir(parents=True,exist_ok=True)
    tag=datetime.now(ZoneInfo('Asia/Shanghai')).strftime('v1_%Y%m%d_%H%M%S')
    path=DEST/f'4_SAGE源码核心架构_{tag}.svg'
    path.write_text('\n'.join(PARTS),encoding='utf-8')
    preview=path.with_name(path.stem+'_preview.png')
    cairosvg.svg2png(url=str(path),write_to=str(preview))
    print(path)
    print(preview)
    detail_diagrams(tag.replace('v1_','v2_'))


if __name__=='__main__':
    main()
