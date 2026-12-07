"""中文：为第4复现文档生成输入、单模块、输出三块式大字SVG和PNG。"""
from datetime import datetime
from html import escape
from pathlib import Path
import json
import cairosvg

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT/'finally new paper/1129 adahome复现/assets'


def draw(stem, cards, version):
    """中文：每张图只解释一个模块，文字固定大字号，不将内部执行步骤塞入图框。"""
    colors = [('#eaf2ff','#1f4c89'),('#e8f6f0','#14543d'),('#fff1dc','#784610')]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="270" viewBox="0 0 1320 270">',
             '<rect width="1320" height="270" fill="white"/>']
    for i, (title, *lines) in enumerate(cards):
        x = 8+i*447
        fill, ink = colors[i]
        parts.append(f'<rect x="{x}" y="8" width="410" height="254" rx="18" fill="{fill}"/>')
        for j, line in enumerate([title]+lines):
            y = 61+j*57
            weight = '700' if j==0 else '500'
            parts.append(f'<text x="{x+205}" y="{y}" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="36" font-weight="{weight}" fill="{ink}">{escape(line)}</text>')
        if i<2:
            parts.append(f'<path d="M {x+416} 135 h 24 m -9 -9 l 9 9 -9 9" fill="none" stroke="#506177" stroke-width="5"/>')
    parts.append('</svg>')
    path=DEST/f'4_{stem}_{version}.svg'
    path.write_text('\n'.join(parts),encoding='utf-8')
    preview=path.with_name(path.stem+'_preview.png')
    cairosvg.svg2png(url=str(path),write_to=str(preview))
    return preview.name


def main():
    """中文：输出带时间版本的新图资源与清单，供正文按模块编号分别引用。"""
    version=datetime.now().strftime('v1_%Y%m%d_%H%M%S')
    DEST.mkdir(parents=True,exist_ok=True)
    specs={
        '主Agent': [('输入','用户请求','工具说明与历史','来自SAGE上下文'),('① 主Agent','DeepSeek选择工具','原版ReAct框架','没有预排工具顺序'),('输出','工具名称与参数','或最终回答','交给宿主执行')],
        'CLIP': [('输入','空间描述','N张候选设备照片','来自原版设备库'),('② CLIP消歧','比较图文向量','ViT-B-32原权重','本机CPU实际计算'),('输出','一个设备ID','交回设备子Agent','再调用控制接口')],
        '条件监控': [('输入','模型编写的条件函数','模拟设备当前状态','来自共享SQLite'),('③ 条件监控','原版转换判断','False → True时通知','后台每10秒轮询'),('输出','用户与后续动作','重新交给主Agent','继续选择控制工具')],
        '评分': [('输入','原题独立预期','执行后的实际状态','来自原版测试函数'),('④ 原测试断言','核对指定关键状态','或核对返回内容','评分不反馈给Agent'),('输出','通过或失败','保存状态与原轨迹','计入固定14题分母')],
    }
    manifest={key:draw(key,cards,version) for key,cards in specs.items()}
    path=DEST/f'4_图表清单_{version}.json'
    path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    path.with_suffix('.中文.md').write_text('最后修改：'+datetime.now().strftime('%Y-%m-%d %H:%M')+'（Asia/Shanghai）\n\n第4文档四张三块式模块图的PNG文件名。\n\n```json\n'+json.dumps(manifest,ensure_ascii=False,indent=2)+'\n```\n',encoding='utf-8')
    print(json.dumps(manifest,ensure_ascii=False))


if __name__=='__main__':
    main()
