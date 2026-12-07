"""中文：为CIDER第5文档生成三块式大字SVG，以偏好亮度37的真实任务串起各阶段。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import cairosvg

DEST=Path(__file__).resolve().parents[1]/'finally new paper/1129 adahome复现/assets'


def diagram(name,cards,tag):
    """中文：每张图只说明一个模块的输入、职责、输出，不在中间框堆内部算法。"""
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="270" viewBox="0 0 1320 270">',
           f'<title>{escape(name)}</title>','<rect width="1320" height="270" fill="white"/>']
    for i,(title,*lines) in enumerate(cards):
        x=8+447*i;fill,ink=[('#eaf2ff','#1f4c89'),('#e8f6f0','#14543d'),('#fff1dc','#784610')][i]
        parts.append(f'<rect x="{x}" y="8" width="410" height="254" rx="18" fill="{fill}"/>')
        for j,line in enumerate([title]+lines):
            parts.append(f'<text x="{x+205}" y="{61+57*j}" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="36" font-weight="{700 if j==0 else 500}" fill="{ink}">{escape(line)}</text>')
        if i<2:parts.append(f'<path d="M {x+416} 135 h24 m-9 -9 l9 9 -9 9" fill="none" stroke="#52667d" stroke-width="5"/>')
    parts.append('</svg>')
    p=DEST/f'5_CIDER_{name}_{tag}.svg';p.write_text('\n'.join(parts),encoding='utf-8')
    preview=p.with_name(p.stem+'_preview.png');cairosvg.svg2png(url=str(p),write_to=str(preview));print(preview.name)


def main():
    """中文：编号①—⑨与正文对应，图中不把云端生成规则等同训练本地模型。"""
    DEST.mkdir(parents=True,exist_ok=True)
    tag=datetime.now(ZoneInfo('Asia/Shanghai')).strftime('v1_%Y%m%d_%H%M%S')
    specs={
        '离线建知识':[('输入','①注册的设备类型','能力字段与合法范围'),('② DeepSeek离线生成','补设备关联与受限规则'),('输出','3条禁止＋3条协同','③程序编译为RDF','与家庭状态、偏好合并')],
        '子图检索':[('输入','④解析出的设备与房间','③RDF图与用户上下文'),('⑤ 程序检索','三跳遍历并限定房间'),('输出','当前房间设备与规则','用户偏好亮度：37','交给⑥本地模型规划')],
        '候选校验':[('输入','⑥Qwen生成的候选计划','公开能力与知识规则'),('⑦ 校验与选优','过滤非法候选后选计划'),('输出','一个合法候选','多份合法时由Qwen选','交给⑧模拟执行')],
        '独立评分':[('输入','①冻结的题目独立预期','⑧执行后实际设备状态'),('⑨ 独立评分程序','比较关键结果与副作用'),('输出','通过或失败及原因','格式合法不代表做对','评分不反馈给Qwen')],
    }
    for name,cards in specs.items():diagram(name,cards,tag)


if __name__=='__main__':
    main()
