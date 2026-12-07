"""中文：重画CIDER原论文核心架构，展示离线知识构建、在线分路与冲突修订回路。"""
from pathlib import Path
from html import escape
from datetime import datetime
from zoneinfo import ZoneInfo
import cairosvg

DEST=Path(__file__).resolve().parents[1]/'finally new paper/1129 adahome复现/assets'
PARTS=[]


def text(x,y,content,size=36,color='#26364b',weight=500,anchor='middle'):
    """中文：保留SVG中的可选择文字，使用统一大字号，不通过缩字塞入细节。"""
    PARTS.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(content)}</text>')


def card(x,y,title,lines,color):
    """中文：一框只讲一个组件的职责；同一行保持左输入、中处理、右输出关系。"""
    fill,ink={'blue':('#eaf2ff','#234c83'),'green':('#e7f4ec','#18563d'),'orange':('#fff1dc','#79501e')}[color]
    PARTS.append(f'<rect x="{x}" y="{y}" width="450" height="230" rx="18" fill="{fill}"/>')
    text(x+225,y+48,title,40,ink,700)
    for i,line in enumerate(lines):text(x+225,y+102+49*i,line,36,ink)


def arrow(path,dashed=False):
    """中文：实线为主数据流，虚线为知识辅助或冲突后的计划修订。"""
    dash=' stroke-dasharray="12 9"' if dashed else ''
    PARTS.append(f'<path d="{path}" fill="none" stroke="#536980" stroke-width="4" stroke-linejoin="round"{dash} marker-end="url(#head)"/>')


def draw(example,tag):
    """中文：用相同位置和编号分别画论文原架构与C017实际实现，避免将角色替换混入原图。"""
    PARTS.clear()
    PARTS.extend(['<svg xmlns="http://www.w3.org/2000/svg" width="1540" height="1120" viewBox="0 0 1540 1120">',
                  '<title>'+('C017如何简化实现CIDER架构：本轮真实模块与结果' if example else 'CIDER原论文核心架构：离线知识、在线意图解析、规划与选择')+'</title>',
                  '<desc>'+('本图用相同编号展示本轮真实组件。原本应为d的请求实测分为c，最终亮度37通过，分类仍错误。未实现冲突后重规划和长期图谱反馈。' if example else '上行为家庭资料到知识图谱。在线依次解释意图解析、子图检索、必需或候选计划、规则检查选优与设备执行。下方虚线依据论文案例表示冲突后修订，不指定迭代次数。')+'</desc>',
                  '<defs><marker id="head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="3" markerHeight="3" orient="auto"><path d="M0 0 L10 5 L0 10Z" fill="#536980"/></marker></defs>',
                  '<g font-family="Microsoft YaHei, sans-serif"><rect width="1540" height="1120" fill="white"/>'])
    text(20,43,'离线：先建立家庭知识',40,'#234c83',700,'start')
    card(20,65,'① 家庭资料',['living.light：亮度30','偏好亮度：37','人工固定15个设备'] if example else ['设备／房间／能力／状态','用户偏好与自动化'],'blue')
    card(545,65,'② DeepSeek离线构建' if example else '② 离线知识构建',
         ['关系发现＋规则格式化','生成3条禁止、3条协同'] if example else ['组织家庭资料并补常识','程序＋云端LLM'],'green')
    card(1070,65,'③ RDF图谱' if example else '③ 本体知识图谱',
         ['134条三元组','设备状态＋偏好＋规则'] if example else ['实体、关系与动态状态','偏好、协同与冲突规则'],'orange')
    arrow('M 478 180 H 537');arrow('M 1003 180 H 1062')
    # 中文：知识图谱也帮助意图消解，不能只画成规划完成后的评分附件。
    if not example:arrow('M 1295 301 V 330 H 770 V 392',True)
    arrow('M 1400 301 V 392',True)
    text(1030,321,'本次将知识交给⑤检索' if example else '知识辅助解析与检索',32,'#536980')
    text(20,365,'在线：按指令类型组织推理',40,'#18563d',700,'start')
    card(20,400,'C017 用户请求' if example else '在线输入',
         ['客厅灯调成我平时','喜欢的亮度'] if example else ['用户原句','位置／占用／现场状态'],'blue')
    card(545,400,'④ 本机Qwen解析' if example else '④ 意图解析',
         ['本轮实际类别：c','识别light与living','Qwen填模板，程序映射'] if example else ['小模型填语义模板','程序映射a—e五类','结合知识消解目标'],'green')
    card(1070,400,'⑤ 程序检索' if example else '⑤ 相关子图检索',
         ['以living.light为种子','保留客厅8个设备','附带偏好亮度37'] if example else ['按意图找到相关实体','提供设备、偏好与规则'],'orange')
    arrow('M 478 515 H 537');arrow('M 1003 515 H 1062')
    arrow('M 1295 638 V 690 H 245 V 742')
    text(770,678,'④的类别与意图 ＋ ⑤检索出的证据',34,'#536980')
    card(20,750,'⑥ Qwen候选计划' if example else '⑥ 计划生成',
         ['候选0：brightness=37','候选1：power=true','两份动作均由模型生成'] if example else ['a/e：必需计划集','b/c/d：候选计划集','由本地小模型生成'],'blue')
    card(545,750,'⑦ 检查与选优',
         ['程序检查：两份均合法','Qwen选择候选0','理由：符合平时偏好'] if example else ['程序检查知识约束','本地小模型评价有效计划'],'green')
    card(1070,750,'⑧ 模拟状态写入' if example else '⑧ 设备执行',
         ['brightness：30 → 37','power仍为false','只有亮度发生变化'] if example else ['选中计划交给执行端','设备状态变化更新③'],'orange')
    arrow('M 478 865 H 537');arrow('M 1003 865 H 1062')
    # 中文：原文案例明确描述冲突后的修订；正文对照表注明本次demo没有该回路。
    if not example:
        arrow('M 770 988 V 1038 H 245 V 988',True)
        text(505,1021,'冲突时修订计划',34,'#536980')
    else:
        text(770,1030,'本次未实现冲突后重规划；候选全被拒绝时停止。',32,'#64748b')
    text(770,1096,'⑨事后评分：亮度37通过；④应为d，分类仍记错误。' if example else '①—⑧是论文主流程；⑨独立评分在后文另画，不混入在线决策。',32,'#536980',600)
    PARTS.append('</g></svg>')
    DEST.mkdir(parents=True,exist_ok=True)
    path=DEST/f'5_CIDER_{"同例实现架构" if example else "论文核心架构"}_{tag}.svg'
    path.write_text('\n'.join(PARTS),encoding='utf-8')
    preview=path.with_name(path.stem+'_preview.png');cairosvg.svg2png(url=str(path),write_to=str(preview))
    print(path.name);print(preview.name)


def scoring(tag):
    """中文：为独立评分生成新版本，去掉将测试答案误标为原论文家庭输入①的旧标记。"""
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="270" viewBox="0 0 1320 270">','<rect width="1320" height="270" fill="white"/>']
    cards=[('输入','冻结的题目独立预期','⑧执行后实际设备状态'),('⑨ 独立评分程序','比较关键结果与副作用'),('输出','任务与分类分开计分','C017亮度37：通过','④类别c对照d：错误')]
    for i,(title,*lines) in enumerate(cards):
        x=8+i*447;fill,ink=[('#eaf2ff','#234c83'),('#e8f6f0','#18563d'),('#fff1dc','#79501e')][i]
        parts.append(f'<rect x="{x}" y="8" width="410" height="254" rx="18" fill="{fill}"/>')
        for j,line in enumerate([title]+lines):
            parts.append(f'<text x="{x+205}" y="{61+j*57}" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="36" font-weight="{700 if j==0 else 500}" fill="{ink}">{escape(line)}</text>')
        if i<2:parts.append(f'<path d="M{x+416} 135 h24 m-9 -9 l9 9 -9 9" fill="none" stroke="#536980" stroke-width="5"/>')
    parts.append('</svg>')
    p=DEST/f'5_CIDER_独立评分_{tag.replace("v1_","v2_")}.svg';p.write_text('\n'.join(parts),encoding='utf-8')
    preview=p.with_name(p.stem+'_preview.png');cairosvg.svg2png(url=str(p),write_to=str(preview));print(preview.name)


def main():
    """中文：总览与同例实现图成对输出，旧版本和已冻结实验输出全部保留。"""
    tag=datetime.now(ZoneInfo('Asia/Shanghai')).strftime('v2_%Y%m%d_%H%M%S')
    draw(False,tag);draw(True,tag);scoring(tag)


if __name__=='__main__':
    main()
