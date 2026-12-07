"""中文：依据SAGE正式轨迹重画四张实例图，取消固定输入输出模板，不重跑实验。"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import base64
import importlib.util
import json
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
CASE = PROJECT / 'sageproject/deepseek_demo/outputs/run_v1/cases/frige_door_light'
PHOTOS = PROJECT / 'sageproject/SAGE-main/sage/testing/assets/images'
MODULE = importlib.util.spec_from_file_location('sage_case_layout', ROOT / '3_生成MiCU完整例题图.py')
DRAW = importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(DRAW)
NOW = datetime.now(timezone(timedelta(hours=8)))
STAMP = NOW.strftime('%Y-%m-%d %H:%M')
VERSION = NOW.strftime('%Y%m%d_%H%M%S')
FRIDGE = '51f02f33-4b43-11bf-2a6d-e7b5cf5be0ee'
LAMP = 'c4b4a179-6f75-48ed-a6b3-95080be6afc6'


def read(path):
    """中文：只读正式run_v1记录，图片直接使用作者随项目提供的原图。"""
    return json.loads(path.read_text(encoding='utf-8'))


def header(title, subtitle):
    """中文：使用与第2、3文档相近的宽版分区，标题直接说明本图要解释的事。"""
    parts = []
    DRAW.text(parts, 32, 44, title, 42, True)
    DRAW.text(parts, 32, 84, subtitle, 32)
    return parts


def arrow(parts, start, end):
    """中文：箭头连接实际发生的先后步骤，模块编号沿用SAGE总架构。"""
    parts.append(f'<path d="M800 {start}V{end}" fill="none" stroke="#6b819b" stroke-width="3" marker-end="url(#arrow)"/>')


def add_step(parts, start, title, values, fill='#eaf1ff', stroke='#bdcde9'):
    """中文：绘制一段完整过程，不额外套输入、处理、输出三个固定模块。"""
    return DRAW.section(parts, start, title, values, fill, stroke)


def export(parts, end, stem, explanation, version=2):
    """中文：保存新版本SVG、PNG预览和同名中文说明，保留旧版本供回退。"""
    name = f'{stem}_v{version}_{VERSION}'
    svg = ROOT / (name + '.svg')
    png = ROOT / (name + '_preview.png')
    assert not svg.exists()
    height = end + 24
    source = '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="{height}" viewBox="0 0 1600 {height}">',
        '<title>SAGE冰箱开门开餐厅灯：正式轨迹实例</title>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#6b819b"/></marker></defs>',
        f'<rect width="1600" height="{height}" fill="#f4f7fb"/>',
        '<g font-family="Microsoft YaHei, sans-serif">', *parts, '</g></svg>',
    ])
    ET.fromstring(source)
    svg.write_text(source, encoding='utf-8')
    DRAW.cairosvg.svg2png(url=str(svg), write_to=str(png))
    (ROOT / (name + '.中文.md')).write_text(
        f'最后修改：{STAMP}（Asia/Shanghai）\n\n# 4 SAGE：{stem}\n\n'
        + explanation + '\n\n本图仅重排说明，未调用DeepSeek、CLIP或模拟设备，未改变正式结果。'
        '①—⑥与正文第0章的模块编号一致；图中A/B/C等仅表示本图阅读顺序。\n\n'
        f'![PNG预览]({png.name})\n', encoding='utf-8'
    )
    return {'svg': svg.name, 'png': png.name}


def photo(parts, x, y, number, identity, selected):
    """中文：嵌入未经改动的原照片，完整标注候选ID，不编造CLIP相似度分数。"""
    fill, stroke = ('#e7f4ed', '#22866f') if selected else ('#ffffff', '#becddd')
    DRAW.card(parts, x, y, 756, 320, fill, stroke)
    DRAW.text(parts, x+22, y+38, f'候选{number}' + ('｜本轮CLIP实际选中' if selected else ''), 34, True)
    data = base64.b64encode((PHOTOS / (identity + '.jpg')).read_bytes()).decode('ascii')
    parts.append(f'<image x="{x+22}" y="{y+56}" width="210" height="240" preserveAspectRatio="xMidYMid meet" href="data:image/jpeg;base64,{data}"/>')
    cursor = DRAW.paragraph(parts, x+250, y+100, '设备ID：\n'+identity, 484, 30, True)
    cursor = DRAW.paragraph(parts, x+250, cursor+18, '设备名：meross-Light-Strip', 484, 30)
    DRAW.paragraph(parts, x+250, cursor+18, '本轮选择：选为餐厅灯。' if selected else '本轮选择：未选中。', 484, 30)


def main():
    """中文：依次生成初始化、照片定位、条件触发和独立验收四张案例图。"""
    decision = read(CASE / 'clip/decision_001.json')
    candidates = json.loads(decision['input'])
    first = read(CASE / 'top_requests/request_001.json')
    second = read(CASE / 'top_requests/request_002.json')
    result = read(CASE / 'result.json')
    assert decision['selected_device'] == LAMP and result['passed']
    for state, door, switch in [
        (first['before'], 'closed', 'off'), (first['after'], 'closed', 'off'),
        (second['before'], 'open', 'off'), (second['after'], 'open', 'on'),
    ]:
        assert state[FRIDGE]['main']['contactSensor']['contact']['value'] == door
        assert state[LAMP]['main']['switch']['switch']['value'] == switch
    figures = {}

    parts = header('本机接入：保留原SAGE工具循环，只替换运行依赖', '本例frige_door_light：当我打开冰箱时，打开餐厅的灯；这一步只准备运行环境。')
    end = add_step(parts, 108, 'A｜run_validation.py先接好四类依赖', [
        '①②③④的语言决策：原GPTConfig.instantiate接到DeepSeekChat，统一使用deepseek-flash。',
        '设备状态：原Mongo客户端接到SQLite，设备工具与后台条件进程读取同一份状态。',
        '②偏好检索：保留真实MiniLM，将向量索引换成本地精确余弦检索；按用户隔离历史。',
        '③a图片消歧：保留原VlmDeviceDetector和CLIP，只适配Windows图片路径及权重加载。',
    ])
    arrow(parts, end, end+30)
    end = add_step(parts, end+36, 'B｜原测试setup()为这道题建立独立家庭状态', [
        '分配test_id，创建原SAGECoordinator；写入10台设备的原始快照，重置条件服务。',
        f'冰箱设备ID：{FRIDGE}；main.contactSensor.contact.value=closed。',
        f'餐厅灯设备ID：{LAMP}；switch=off，switchLevel.level=0。',
        '⑤条件注册与⑥后台监控仍用原组件，共享本题数据库；没有预先手写本题执行结果。',
    ], '#e7f4ed', '#a7cdb7')
    arrow(parts, end, end+30)
    end = add_step(parts, end+36, 'C｜把真实请求交给①主Agent，后续工具由模型选择', [
        first['command'],
        '本轮实际先查②偏好，再让③定位设备，随后④写条件函数、⑤登记条件、⑥等待事件。',
        '这是封存轨迹中发生的调用顺序；外围程序只初始化工具与状态，没有按题目写死这条工具序列。',
        '原Agent继续使用Thought／Action／Action Input和Observation文本循环；本轮没有改成原生API tools协议。',
    ], '#eaf5fa', '#afc8dd')
    figures['initialization'] = export(parts, end, '4_SAGE简版初始化', '把初始化适配、原题setup与主Agent接管分开呈现，明确DeepSeek、SQLite、MiniLM和CLIP分别接在哪里。')

    parts = header('③a找餐厅灯：四盏同名灯，对照原照片定位到具体设备', 'call_00139：③设备子Agent自主调用照片消歧；CLIP在CPU运行，本图展示正式记录中的候选与选择。')
    end = add_step(parts, 108, 'A｜名字无法区分：四个候选都叫meross-Light-Strip', [
        f'③提供的空间描述为“{candidates["disambiguation_information"]}”，即餐厅；候选设备数为{decision["candidate_count"]}。',
        f'③a使用原CLIP {decision["model"]}，比较文字描述与各候选原照片。',
    ])
    top = end+20
    for number, identity in enumerate(candidates['devices'], 1):
        x = 32 if number % 2 else 812
        y = top + ((number-1)//2)*340
        photo(parts, x, y, number, identity, identity == LAMP)
    end = top+660
    arrow(parts, end, end+30)
    end = add_step(parts, end+36, 'B｜定位结果交回③，接着读取设备状态；此时餐厅灯仍关着', [
        f'CLIP实际选中的完整设备ID：{decision["selected_device"]}。',
        '③随后通过get_attribute读取：冰箱main门=closed；餐厅灯switch=off。',
        '本阶段完成“找到哪盏灯”；之后由④⑤登记开门条件，⑥等到事件发生才再次交给①③执行。',
    ], '#e7f4ed', '#a7cdb7')
    figures['clip'] = export(parts, end, '4_SAGE本例CLIP', '嵌入本次实际使用的四张作者原照片，完整展示候选ID，并高亮正式decision_001选择的餐厅灯。不编造相似度数值，定位完成时灯仍为off。')

    parts = header('④⑤登记条件 → ⑥等开门 → ①③再执行开灯', '同一道题分成两次顶层请求：request_001只完成登记，request_002才实际调用开灯工具。')
    end = add_step(parts, 108, 'A｜④试跑成功后，⑤登记“冰箱main门打开”这个条件', [
        '条件函数：is_main_fridge_door_open；读取main.contactSensor.contact.value是否等于open。',
        '当前门closed，函数返回False；notify_when=true，用户abhisek，后续动作为打开已识别的餐厅灯。',
        'request_001结束：①回复已设置；冰箱仍closed，灯仍off。函数试跑中的真实异常与修正保留在正文3.3。',
    ])
    arrow(parts, end, end+30)
    end = add_step(parts, end+36, 'B｜原测试写入开门事件，⑥后台程序观察到False→True', [
        f'测试程序把冰箱{FRIDGE}的main门状态从closed改为open。',
        '⑥独立进程按原10秒周期运行已登记函数；匹配notify_when=true后发出通知。轮询本身不调用DeepSeek。',
        '这一刻的实际状态：门open，灯off；发出通知后，开灯动作还没有执行。',
    ], '#eeedfb', '#c7c1df')
    arrow(parts, end, end+30)
    end = add_step(parts, end+36, 'C｜外围程序接到通知，第二次调用①；①选择③设备工具', [
        'listen(config)取得“用户＋后续动作”，调用coordinator.execute；保存为request_002。',
        f'后续动作已带完整灯ID {LAMP}，无需再次做照片定位。',
        'call_00153中①选择③；③查API计划后，在call_00156调用原ExecuteCommandTool。',
    ], '#eaf5fa', '#afc8dd')
    arrow(parts, end, end+30)
    command = {'device_id': LAMP, 'component': 'main', 'capability': 'switch', 'command': 'on', 'args': []}
    end = add_step(parts, end+36, 'D｜模拟API执行命令并写回状态，餐厅灯这时才变成on', [
        json.dumps(command, ensure_ascii=False, separators=(',', ':')),
        'ExecuteCommandTool → 官方fake_requests模拟接口 → SQLite状态写入。',
        'request_002.after：冰箱main门=open，餐厅灯switch=on；③、①再返回完成回答。',
    ], '#e7f4ed', '#a7cdb7')
    figures['notification'] = export(parts, end, '4_SAGE本例通知', '沿实际记录解释条件试跑、注册、外部事件、后台通知、第二次主Agent请求和设备命令。区分“通知已发出”和“设备动作已执行”。')

    parts = header('独立验收：开门执行后，餐厅灯开关on或亮度大于0', '原断言在运行前固定；本轮实际满足开关on这一项。后端是SmartThings模拟接口。')
    end = add_step(parts, 108, 'A｜先看同一道题的四个实际时点', [
        '初始化：冰箱main门closed；餐厅灯switch=off、level=0。',
        'request_001.after：条件登记完成；门closed，灯off。',
        'request_002.before：测试已写开门事件；门open，灯仍off。',
        'request_002.after：③执行命令完成；门open，灯switch=on、level仍为0。',
    ])
    arrow(parts, end, end+30)
    end = add_step(parts, end+36, 'B｜外围评分程序将原题独立预期与执行后实际状态比较', [
        f'被检查设备：餐厅灯{LAMP}。',
        '原断言要求：事件发生并执行后，switch为on，或者switchLevel.level大于0。',
        '实际读回：switch=on，level=0；满足switch为on这一分支。',
        f'result.json保存passed={str(result["passed"]).lower()}；本题通过。',
    ], '#e7f4ed', '#a7cdb7')
    end = add_step(parts, end+20, '验收边界：最终断言与过程观察分开理解', [
        '四个时点来自封存轨迹，用于讲清过程；原题最终断言主要检查事件后的灯开关或亮度。',
        '它没有把所有中间状态、副作用和新场景逐项判分，也没有连接HA或真实硬件。',
        '正式14题共11题通过、3题失败；分母固定，评分结果不反馈给模型要求修正后重答。',
    ], '#fff3df', '#dfc28f')
    figures['evaluation'] = export(parts, end, '4_评分', '用四个真实时点和原断言的实际条件说明为什么本题通过，同时保留中间过程未被全部断言覆盖的边界。', version=3)

    index = ROOT / '4_SAGE实例配图清单.json'
    index.write_text(json.dumps(figures, ensure_ascii=False, indent=2), encoding='utf-8')
    index.with_suffix('.中文.md').write_text(
        f'最后修改：{STAMP}（Asia/Shanghai）\n\n# 4 SAGE实例配图清单\n\n'
        '本清单依次记录初始化、CLIP定位、条件触发、独立评分的新SVG与PNG；总体源码架构图保持原样。\n\n```json\n'
        + json.dumps(figures, ensure_ascii=False, indent=2) + '\n```\n', encoding='utf-8'
    )
    print(json.dumps(figures, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
