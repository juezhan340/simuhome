"""生成11文档使用的横向论文结构图及PNG预览，所有模块文字均为人工归纳。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import cairosvg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
STAMP = '20261126_1602'
# 每条记录对应一篇论文：顶部研究问题，下方三个解决模块。
PAPERS = [
 ('01_VCU-LLM', '资源有限的家居端侧，怎样理解模糊指令并及时生成合理控制计划？', [
  ('按需筛选家居知识', '句子分类判断信息需求', '调控因素映射候选设备', '减少无关上下文与幻觉'),
  ('合成数据与领域微调', '构造多家庭指令—计划对', '微调轻量模型理解意图', '同时稳定控制计划格式'),
  ('复用前缀与约束输出', '管理可复用的KV缓存', '限制无关的生成内容', '降低端侧计划生成开销')]),
 ('02_AdaHome', '本地小模型怎样按需理解不同指令，并持续适应个人偏好？', [
  ('意图感知的规划分流', '识别直接／间接／模糊', '直接请求走简短提示', '需要解释时走推理规划'),
  ('短草稿替代长推理', 'Chain-of-Draft提示', '少量意图草稿＋JSON', '单次生成得到控制动作'),
  ('从纠正中适应偏好', '语义相似度检索交互', '时间衰减加权设备状态', '确认与纠正持续写回')]),
 ('03_LocalIntent', '请求需要命令、规则、澄清还是拒绝，怎样生成后端可接受的结果？', [
  ('区分普通与持久规则', '先判定输出结果分支', '普通分支保留三种结果', '避免未来条件被立即执行'),
  ('按结果组织提示与结构', '各分支读取所需能力', '分别规定字段与语义约束', '设备、动作和参数接地'),
  ('确定性校验与修复', '检查实体、类型与取值', '失败阻止下游交接', '可反馈错误引导再生成')]),
 ('04_MiCU', '家居数据稀缺、领域适配不足、设备描述冗长，怎样提升指令理解？', [
  ('真实日志驱动合成', '简单样本采用模板扩展', '困难日志结合RAG标注', '自优化与投票提高质量'),
  ('分阶段领域后训练', '课程学习先易后难', '推理轨迹监督与冷启动', '再用强化学习提升理解'),
  ('设备规格压缩成token', '特殊token代表长规格', '映射与问答训练学语义', '形成MiCU-fast变体')]),
 ('05_HomeGenii', '非程序员怎样用自然语言创建含条件、计算和外部API的增强TAP？', [
  ('有代表性的专家规则库', '分层分类组织家居需求', '抽取可复用的设计模式', '形成参数化增强规则'),
  ('先聚类再检索示例', '联合行为与词汇语义', '先找相关规则簇', '再排序规则并补家居上下文'),
  ('压缩示例并验证生成', '保留语义锚点减少token', '平台结构校验与自纠错', '结合用户核对实际意图')]),
 ('06_MemAura', '长期设备日志又长又杂，怎样提取可用的个性化上下文？', [
  ('记忆图管理上下文', '组织用户、设备与行为', '检索关联历史与偏好', '避免把全部原始日志入模'),
  ('周期模式补时间先验', '学习重复出现的行为', '给定时间预测行为偏好', '补充单条日志缺失的信息'),
  ('意图与画像逐步演化', '指令拆成细粒度意图', '增量更新高层用户画像', '遗忘使过时偏好逐渐退出')]),
 ('07_IoTGPT', '家居任务反复从头推理又慢又不稳定，怎样复用知识并保留个性？', [
  ('分解—推导—精炼', '任务拆成设备相关子任务', '先形成带占位符的命令', '再填入情境与偏好参数'),
  ('分层任务记忆与复用', '任务、子任务和命令关联', '跨请求复用已有子任务', '减少重复的大模型调用'),
  ('设备无关偏好与审核', '偏好表达成环境属性', '在不同设备间适配参数', '用户审查反馈更新记忆')]),
 ('08_Trail', '本地模型会编造动作，也会误解指令，怎样约束执行并可靠拒绝？', [
  ('注册表生成类型化候选', '从当前家庭取有效选项', '逐层选择房间、设备、操作', '把开放生成改成有限选择'),
  ('参数检查与置信拒绝', '按签名和范围校验参数', '状态支持相对量解释', '不可靠的路径允许弃权'),
  ('结构化对话记忆', '保存别名、偏好与指代', '从历史补全当前请求', '用鲁棒性与多轮集检验')]),
 ('09_HomeFlow', '丰富家居交互缺少可验证训练轨迹，怎样形成数据与模型改进闭环？', [
  ('可执行家庭与任务目标', 'HomeEnv＋HomeMaker', 'Blueprint编译用户意图', '用状态条件表达任务成功'),
  ('搜索并验证多轮轨迹', 'MCTS-Flow展开交互分支', '环境反馈筛选可行轨迹', '减少纯文本合成的虚假成功'),
  ('SFT与逐步执行反馈RL', '轨迹监督建立领域能力', 'Step-wise RLVE继续优化', '在动态交互中迭代改进')]),
 ('10_SimuHome', '静态API评测看不到时间、环境变化和不可行请求，怎样检验家居Agent？', [
  ('Matter接地的模拟器', '设备操作影响环境变量', '保留设备能力与运行约束', '支持API交互和状态观察'),
  ('时间加速与调度', '推进模拟时间执行工作流', '检验时间依赖与操作顺序', '无需等待真实小时级过程'),
  ('可行与不可行任务评测', '查询、隐含意图与控制', '加入工作流和冲突情形', '按状态与判断协议评估')]),
 ('11_SMH-Bench', '多设备动态家庭中，怎样评测接地推理、行动及不应改变的状态？', [
  ('有状态HomeEnv执行', '动作实际改变模拟状态', '比较目标与实际结果', '检查非目标设备保持不变'),
  ('任务与家庭复杂度分层', '7大类、22个细分类', '覆盖自动化与个性化等', '从小家庭到135台设备'),
  ('双协议与混合验证', '直接推理DR与工具式EIA', '动作／触发条件程序核验', '语言类结果结合评判协议')]),
 ('12_PEC-Home', '越熟悉越省略的家居对话中，怎样评测多用户指代与变化的偏好？', [
  ('构造长期个性化交互', '多用户具有不同偏好', '同一用户随环境改变偏好', '让上下文决定意图'),
  ('控制渐进省略程度', '从完整表达逐步省略', '构造四级配对指令', '追踪房间、设备与操作线索'),
  ('诊断已有模型的缺口', '比较零样本、ICL与RAG', '工具支持保存与检索历史', '检验省略增加后的执行下降')]),
 ('13_CASPER', '用户怎样创建、修改并理解相互影响的自动化，同时保持控制感？', [
  ('对话逐步澄清与生成', '对话管理器整理用户意图', '独立生成器产出正式规则', '按当前HA实体校验'),
  ('问题检测与迭代修改', '检查冲突及意外触发链', '解释问题并建议调整', '生成—校验—修改循环'),
  ('可视化与对话协同', '规则与环境状态共同展示', '两种界面同步反馈修改', '通过用户研究考察使用')]),
 ('14_Priority-Driven', '智能居住机器人如何响应新请求、处理优先级冲突并减少反复推理？', [
  ('主管与专职Agent调度', '主管拆解并分配任务', '优先级协调并发与抢占', '保持新请求可进入系统'),
  ('行为树作为MCP工具', '把重试与恢复封装执行', '调用高层闭环行为', '减少模型逐个操作原语'),
  ('0.6B按角色微调', '主管与专职模型分别LoRA', '学习各自结构化工具调用', '完整系统与模型评测分开')]),
]

def draw_svg(problem, modules):
    # 顶部问题横条向下连接三个并列方案；不把它们误画成严格的执行流水线。
    chunks = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="250" viewBox="0 0 1040 250">',
              '<rect width="1040" height="250" fill="white"/>',
              '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">',
              '<rect x="16" y="10" width="1008" height="58" rx="9" fill="#eaf1fb" stroke="#94acd0"/>',
              f'<text x="520" y="45" font-size="20" text-anchor="middle" fill="#17365c">{escape(problem)}</text>',
              '<path d="M520 68V88M180 88H860M180 88V110M520 88V110M860 88V110" fill="none" stroke="#7d91a9" stroke-width="1.7"/>']
    colors = [('#edf5fe','#8fb5df'),('#eff8f4','#96bdac'),('#fff6e9','#d9b578')]
    for i, module in enumerate(modules):
        # 模块正文固定三行，控制宽度和高度，避免文档中出现过大的图。
        x = 20 + i * 340
        fill, stroke = colors[i]
        chunks += [f'<rect x="{x}" y="110" width="320" height="124" rx="9" fill="{fill}" stroke="{stroke}"/>',
                   f'<text x="{x+160}" y="139" text-anchor="middle" font-size="20" font-weight="bold" fill="#203f5c">{escape(module[0])}</text>']
        for j, line in enumerate(module[1:]):
            chunks.append(f'<text x="{x+160}" y="{168+j*25}" text-anchor="middle" font-size="18" fill="#354c60">{escape(line)}</text>')
    return '\n'.join(chunks+['</g></svg>'])

def main():
    # 为每幅SVG生成同名PNG和中文说明，并生成可逐张核对的总览图。
    now = datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')
    previews = []
    for key, problem, modules in PAPERS:
        p = ROOT / f'11_图{key}_问题与方案_v1_{STAMP}.svg'
        if p.exists():
            raise FileExistsError(f'避免覆盖已经引用的SVG，请更新STAMP或版本：{p}')
        p.write_text(draw_svg(problem, modules),encoding='utf-8')
        preview = p.with_name(p.stem+'_preview.png')
        cairosvg.svg2png(url=str(p),write_to=str(preview))
        text = f'# {key}结构图说明\n\n最后修改：{now}（Asia/Shanghai）\n\n顶部横条表示论文研究问题，下方三框表示本文对方案结构的归纳，连线表示方案服务于同一问题，不表示严格执行顺序。这是重新绘制的讲解图，未复制原论文图片。各框细节、证据边界和论文来源见11主文档对应小节。\n\n研究问题：{problem}\n\n'
        text += '\n\n'.join('；'.join(m)+'。' for m in modules)+'\n'
        p.with_suffix('.中文.md').write_text(text,encoding='utf-8')
        previews.append((key,preview))
    font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
    for start in range(0,len(previews),7):
        items = previews[start:start+7]
        sheet = Image.new('RGB',(1040,len(items)*280),'#f2f4f7')
        dr = ImageDraw.Draw(sheet)
        for i,(key,p) in enumerate(items):
            dr.text((16,i*280+3),key,font=font,fill='#17365c')
            sheet.paste(Image.open(p).convert('RGB'),(0,i*280+30))
        sheet.save(ROOT/f'11_图表总览_{start//7+1}_preview.png')
    print(f'生成 {len(previews)} 幅SVG、PNG和中文说明。')

if __name__ == '__main__':
    main()
