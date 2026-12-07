"""中文：围绕原版冰箱开门题，为SAGE简版实现说明生成三块式大字模块图。"""
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from html import escape
import cairosvg

DEST=Path(__file__).resolve().parents[2]/'finally new paper/1129 adahome复现/assets'


def draw(name,cards,tag):
    """中文：每图只表达一个模块的实际输入和输出，正文另外解释内部处理与证据。"""
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="270" viewBox="0 0 1320 270">',
           f'<title>{escape(name)}</title>','<rect width="1320" height="270" fill="white"/>']
    for i,(title,*lines) in enumerate(cards):
        x=8+i*447
        fill,ink=[('#eaf2ff','#1f4c89'),('#e8f6f0','#14543d'),('#fff1dc','#784610')][i]
        parts.append(f'<rect x="{x}" y="8" width="410" height="254" rx="18" fill="{fill}"/>')
        for j,line in enumerate([title]+lines):
            parts.append(f'<text x="{x+205}" y="{61+j*57}" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="36" font-weight="{700 if j==0 else 500}" fill="{ink}">{escape(line)}</text>')
        if i<2:
            parts.append(f'<path d="M {x+416} 135 h 24 m -9 -9 l 9 9 -9 9" fill="none" stroke="#506177" stroke-width="5"/>')
    parts.append('</svg>')
    path=DEST/f'4_SAGE{name}_{tag}.svg'
    path.write_text('\n'.join(parts),encoding='utf-8')
    preview=path.with_name(path.stem+'_preview.png')
    cairosvg.svg2png(url=str(path),write_to=str(preview))
    print(preview.name)


def main():
    """中文：按真实轨迹绘制初始化、餐厅灯消歧、门状态触发三个局部；不修改旧图和实验记录。"""
    tag=datetime.now(ZoneInfo('Asia/Shanghai')).strftime('v1_%Y%m%d_%H%M%S')
    DEST.mkdir(parents=True,exist_ok=True)
    specs={
        '简版初始化':[('输入','官方源码与原题','DeepSeek API配置','本地MiniLM、CLIP'),('宿主运行时适配','让原Agent使用新依赖'),('输出','①—⑥原组件可运行','DeepSeek负责LLM','SQLite保存设备状态')],
        '本例CLIP':[('输入','描述：dining room','四盏同名灯具的照片'),('③a 原版CLIP','比较描述与候选照片'),('输出','选中餐厅灯设备ID','c4b4…afc6','交回③，暂未开灯')],
        '本例通知':[('输入','⑤已登记的条件函数','main门：closed→open'),('⑥ 后台监控','检测真假结果的转换'),('输出','用户：abhisek','后续动作：开餐厅灯','经宿主再次调用①')],
    }
    for name,cards in specs.items():
        draw(name,cards,tag)


if __name__=='__main__':
    main()
