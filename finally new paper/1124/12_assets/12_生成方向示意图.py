"""生成12文档的十幅研究方向示意图；内容为候选方案，不表示已经实现。"""
from pathlib import Path
from html import escape
from datetime import datetime
from zoneinfo import ZoneInfo
import cairosvg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
STAMP = '20261126_1728'
# 每个方向只保留一个领域问题和三个相互依赖的方案模块。
DIRECTIONS = [
 ('01_虚实语义迁移', '同一小模型在虚拟家庭学到的控制能力，怎样可靠迁移到真实HA？', [
  ('统一可执行语义契约','能力、参数与错误含义对齐','区分受理、状态确认与效果'),
  ('双后端成对一致性检查','相同任务及动作轨迹回放','定位映射与执行差异'),
  ('小模型迁移与现实核验','虚拟端训练，HA端测试','量化迁移损失和适配成本')]),
 ('02_丰富能力与时限', '极小模型怎样保留多类家居能力，并在真实端侧的响应预算内完成？', [
  ('任务与困难维度共同分层','查询、组合控制与多轮交互','同时改变状态、步骤和例外'),
  ('正确且经济的领域训练','可执行数据与教师轨迹','SFT后按实际收益考虑RL'),
  ('能力与时延联合评测','逐类预算内正确完成','手机及Jetson实际运行')]),
 ('03_按需预算Harness', '何时直接执行，何时补查、思考或澄清，才能获得最大的交互收益？', [
  ('从状态与证据判断需求','用户指令＋已知家庭上下文','识别缺什么与能否补足'),
  ('学习或校准配置选择','比较快慢配置的真实结果','选择工具、推理与步数预算'),
  ('反馈驱动升级与停止','失败时定向补查或修复','计入选择、检索和重试成本')]),
 ('04_现实失败驱动训练', '虚拟训练中的高成功率，怎样转化为真实设备上的鲁棒能力？', [
  ('采集并归类迁移失败','延迟、陈旧状态和动作拒绝','区分策略错误与映射错误'),
  ('构造成对反事实场景','同一意图改变执行条件','只保留可核查的成功判据'),
  ('训练与独立家庭验证','学习补查、等待与有效恢复','检验真实失败率是否下降')]),
 ('05_跨家庭能力泛化', '设备名、家庭配置和能力组合变化后，小模型怎样减少重新适配？', [
  ('以能力描述替代品牌记忆','参数范围、组件与动作关联','保留设备特有约束'),
  ('组合与命名变化训练','改名、增删、重排与换设备','隔离未见家庭和能力组合'),
  ('同策略的跨家庭迁移','冻结模型与提示主结构','核查新设备和用户配置负担')]),
 ('06_低生成开销交互', '怎样减少家居调用中的无效生成，同时保持设备选择与参数含义？', [
  ('紧凑的语义表示','短引用、差量状态与动作','明确映射和有效作用域'),
  ('结构约束与确定性展开','模型只产生必要决策字段','程序恢复完整后端调用'),
  ('验证语义与端侧净收益','对比同义长短表示','计算缓存、解析与错误成本')]),
 ('07_领域草稿与解码', '家居结构化输出何时值得使用领域DSpark与约束解码加速？', [
  ('适配目标与领域轨迹','目标模型匹配的草稿训练','覆盖真实短长输出和参数'),
  ('约束一致的目标验证','同一语法及有效参数处理','仅提交目标模型接受的内容'),
  ('按设备净收益启停','测草稿、验证及切换成本','短调用可关闭，长输出再开')]),
 ('08_可核验的复合执行', '多设备任务怎样少走模型轮次，又及时发现部分失败和状态变化？', [
  ('显式动作依赖与前提','模型给目标、顺序与例外','区分独立动作和状态依赖'),
  ('有边界的批次执行器','独立动作合并调用','前提失效与部分失败返回'),
  ('结果确认与局部续行','根据回读只修复失败部分','报告实际完成而非已受理')]),
 ('09_执行中局部纠正', '组合控制已经部分执行时，用户补充或改口怎样及时准确生效？', [
  ('结构化记录意图版本','目标、例外与临时条件','结合已经执行的实际状态'),
  ('阻止过时动作继续提交','取消待发动作并核对在途项','可恢复时补偿并局部重规划'),
  ('纠正时机训练与评测','同一纠正在不同阶段到达','测误动作、恢复与重说负担')]),
 ('10_规则固化与局部维护', '成功控制怎样变成可维护自动化，后续小改又不破坏已有行为？', [
  ('从轨迹抽取持久规则','分清一次执行与长期意图','补齐触发和适用条件'),
  ('范围明确的局部修改','读取旧版本及用户改动','区分临时例外和永久变更'),
  ('成对验证与行为差异','核对新目标及原有保留项','向用户展示变化后再部署')]),
]

def svg(problem, modules):
    # 问题长横条连接三组方案；并列关系不代表固定的执行顺序。
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="218" viewBox="0 0 1040 218">',
           '<rect width="1040" height="218" fill="white"/>',
           '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">',
           '<rect x="16" y="8" width="1008" height="54" rx="9" fill="#eaf1fb" stroke="#94acd0"/>',
           f'<text x="520" y="41" text-anchor="middle" font-size="20" fill="#17365c">{escape(problem)}</text>',
           '<path d="M520 62V82M180 82H860M180 82V101M520 82V101M860 82V101" fill="none" stroke="#879bb2" stroke-width="1.6"/>']
    for i,(title,line1,line2) in enumerate(modules):
        # 固定两行解释，保持横图扁平、文字可读。
        x=20+i*340
        fill,stroke=[('#edf5fe','#8fb5df'),('#eff8f4','#96bdac'),('#fff6e9','#d9b578')][i]
        out.append(f'<rect x="{x}" y="101" width="320" height="102" rx="9" fill="{fill}" stroke="{stroke}"/>')
        for y,text,size,weight in [(131,title,20,'bold'),(160,line1,18,'normal'),(187,line2,18,'normal')]:
            out.append(f'<text x="{x+160}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="{weight}" fill="#25445f">{escape(text)}</text>')
    return '\n'.join(out+['</g></svg>'])

def main():
    # 输出SVG、同名PNG与中文说明，并生成两张可检查每幅图的总览。
    now=datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')
    previews=[]
    for key,problem,modules in DIRECTIONS:
        p=ROOT/f'12_图{key}_v1_{STAMP}.svg'
        if p.exists():
            raise FileExistsError(f'不得覆盖被引用的旧SVG；请更新版本与STAMP：{p}')
        p.write_text(svg(problem,modules),encoding='utf-8')
        png=p.with_name(p.stem+'_preview.png')
        cairosvg.svg2png(url=str(p),write_to=str(png))
        text=f'# {key}示意图说明\n\n最后修改：{now}（Asia/Shanghai）\n\n顶部表示研究问题，下方三框是候选方案的结构归纳，连线不表示固定执行顺序。图中内容属于待验证的设计，未声称已经实现。具体论文依据、实验与边界见12主文档对应方向。\n\n问题：{problem}\n\n'
        text+='\n\n'.join('；'.join(m)+'。' for m in modules)+'\n'
        p.with_suffix('.中文.md').write_text(text,encoding='utf-8')
        previews.append((key,png))
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
    for start in range(0,len(previews),5):
        items=previews[start:start+5]
        sheet=Image.new('RGB',(1040,len(items)*248),'#f2f4f7')
        draw=ImageDraw.Draw(sheet)
        for i,(key,png) in enumerate(items):
            draw.text((16,i*248+3),key,font=font,fill='#17365c')
            sheet.paste(Image.open(png).convert('RGB'),(0,i*248+30))
        sheet.save(ROOT/f'12_方向总览_{start//5+1}_preview.png')
    print('十幅方向图、同名预览、中文说明和两张总览已生成。')

if __name__=='__main__':
    main()
