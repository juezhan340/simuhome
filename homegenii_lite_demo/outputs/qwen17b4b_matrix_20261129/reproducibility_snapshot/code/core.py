"""中文：实现轻量聚类检索、上下文检索、语义锚定压缩、生成与验证纠错链路。"""

import ast
from copy import deepcopy
from datetime import datetime
import json
import os
from pathlib import Path
import re
import time
import uuid
from zoneinfo import ZoneInfo

# 中文：小索引只用单线程，避免Windows上MKL的小批量聚类开销和线程警告。
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")
import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity

from fixtures import expert_rules, make_home, demo_cases
from runtime import parse_script, Home, Engine


SYSTEM = """你是增强TAP规则生成器，只返回JSON对象，不加Markdown。
不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。
字段严格为name(短名称)、trigger(对象)、script(Python脚本字符串)、intent(一句话)、plan(字符串列表)。
触发器kind只可选time/state/numeric_state/interval。
time包含at=HH:MM；state包含entity_id(字符串或列表)、to，可选from与for_seconds；
numeric_state包含entity_id、above或below，可选for_seconds；interval包含seconds。
script不定义函数，不import、不while、不用列表推导、lambda、异常或动态执行；使用赋值、if/elif/else、for遍历devices即可。
可用API：hass.states.get(entity_id).state是字符串；hass.services.call(domain,service,dict)。
已开放switch/light的turn_on/turn_off，参数只能有entity_id；notify.demo的参数只能有字符串message。
devices是全部设备的字典列表，字段entity_id/domain/tags/state/name；不要凭空假设标签。
home.weather()返回本地演示天气{rain:bool,source:demo_fixture}。
memory是每条规则持久化的字典，读可用memory.get(key,default)，写用memory[key]=value。
event包含entity_id、time(虚拟秒)，状态事件还含old_state/new_state。
可调用float/int/str/len/sum/min/max/abs/round；可用列表、字典、运算和比较。
使用环境里真实存在的实体和服务；只执行用户要求的操作，保留无关设备。
查询/例子经压缩仅供参考，用户原需求为准；不要把专家例子直接照抄。
"""


def stamp():
    """中文：统一文档更新时间，避免预览缓存误判。"""
    return datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y-%m-%d %H:%M")


def write_json(path, data, title="运行数据"):
    """中文：每份生成JSON同时写同名中文说明，内容与输入输出可以追溯。"""
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, indent=2)
    path.write_text(text, encoding="utf-8")
    summary = text if len(text) < 18000 else text[:16000] + "\n...（完整记录见同名JSON）"
    path.with_suffix(".中文.md").write_text(f"# {title}\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n"
        f"同名JSON保存本次{title}。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。\n\n```json\n{summary}\n```\n", encoding="utf-8")


def behavior_features(code):
    """中文：用控制流计数替代BERT/GNN行为向量，保留分支、循环、状态、计算等差别。"""
    nodes = list(ast.walk(ast.parse(code)))
    return np.array([sum(isinstance(n, k) for n in nodes) for k in
        (ast.If, ast.For, ast.Call, ast.Compare, ast.Assign, ast.BinOp, ast.Subscript)] +
        [int("memory" in code), int("weather" in code)], dtype=float)


def compress_code(code):
    """中文：通过AST重新序列化去注释和冗余格式，同时逐节点确认语义锚点未变。"""
    tree = parse_script(code)
    result = ast.unparse(tree)
    if ast.dump(tree, include_attributes=False) != ast.dump(ast.parse(result), include_attributes=False):
        raise ValueError("压缩改变了AST，拒绝使用")
    return result


class Retriever:
    """中文：四簇相似度融合聚类、轻量分类器路由前三簇，再在簇内排序。"""

    def __init__(self, rules=None, n_clusters=4):
        """中文：默认索引25条，也允许实验注入独立参考库；不复现论文神经网络权重。"""
        self.rules = deepcopy(rules) if rules is not None else expert_rules()
        if not 2 <= n_clusters <= len(self.rules): raise ValueError('聚类数必须介于2和参考规则数量之间')
        texts = [x["description"] + " " + x["rule"]["script"] for x in self.rules]
        self.vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(2, 4), sublinear_tf=True)
        self.lexical = self.vectorizer.fit_transform(texts)
        behavior = np.vstack([behavior_features(x["rule"]["script"]) for x in self.rules])
        self.fusion = 0.5 * cosine_similarity(behavior) + 0.5 * cosine_similarity(self.lexical)
        self.labels = KMeans(n_clusters=n_clusters, random_state=42, n_init=10).fit_predict(self.fusion)
        self.router = LogisticRegression(random_state=42, max_iter=300).fit(self.lexical, self.labels)

    def search(self, query):
        """中文：记录真实路由概率和检索分数，使检索过程可检查。"""
        vector = self.vectorizer.transform([query])
        probs = self.router.predict_proba(vector)[0]
        order = np.argsort(probs)[::-1][:3]
        clusters = self.router.classes_[order].tolist()
        scores = cosine_similarity(vector, self.lexical)[0]
        candidates = [i for i, label in enumerate(self.labels) if int(label) in clusters]
        ranked = sorted(candidates, key=lambda i: float(scores[i]), reverse=True)[:2]
        results = [dict(deepcopy(self.rules[i]), cluster=int(self.labels[i]), score=round(float(scores[i]), 5)) for i in ranked]
        return results, {"library_size": len(self.rules), "cluster_count": len(self.router.classes_),
            "selected_clusters": clusters, "probabilities": {
            str(int(c)): round(float(p), 5) for c, p in zip(self.router.classes_, probs)},
            "rules": [{"id": x["id"], "cluster": x["cluster"], "score": x["score"]} for x in results]}


def retrieve_context(query, retrieved, home):
    """中文：利用检索代码中的实体与家庭名称词项，提取相关状态和能力。"""
    code = "\n".join(x["rule"]["script"] for x in retrieved)
    entities = home["entities"]
    selected = {eid for eid in entities if eid in code or entities[eid]["name"].split()[0] in query}
    if any(word in query for word in ("所有", "非必要", "安防", "夜灯", "浇水", "离家")):
        selected.update(eid for eid, item in entities.items() if item["domain"] in {"switch", "light", "input_select"})
    descriptions = [eid + " " + x["name"] for eid, x in entities.items()]
    vec = TfidfVectorizer(analyzer="char", ngram_range=(2, 3))
    matrix = vec.fit_transform(descriptions + [query])
    similarity = cosine_similarity(matrix[-1], matrix[:-1])[0]
    selected.update(list(entities)[i] for i in np.argsort(similarity)[-4:])
    return {"entities": [dict(entities[eid], entity_id=eid) for eid in entities if eid in selected],
            "services": {"switch/light": {"turn_on/turn_off": {"entity_id": "string"}},
                         "notify.demo": {"message": "string"}},
            "weather_adapter": {"returns": {"rain": "bool"}, "source": "demo_fixture"}}


def validate_rule(spec, home):
    """中文：检查输出结构、触发器、实体、常量服务与受限脚本语法。"""
    if not isinstance(spec, dict): raise ValueError("输出必须是对象")
    if set(spec) != {"name", "trigger", "script", "intent", "plan"}: raise ValueError("规则必须包含且仅包含name/trigger/script/intent/plan")
    if not isinstance(spec["name"], str) or not spec["name"].strip(): raise ValueError("name必须为非空字符串")
    if not isinstance(spec["intent"], str) or not isinstance(spec["plan"], list) or not all(isinstance(p, str) for p in spec["plan"]): raise ValueError("意图及计划类型错误")
    trigger = spec["trigger"]
    if not isinstance(trigger, dict): raise ValueError("trigger必须为对象")
    kind = trigger.get("kind")
    if kind not in {"time", "state", "numeric_state", "interval"}: raise ValueError("未知触发器kind")
    permitted = {"time": {"kind", "at"}, "state": {"kind", "entity_id", "to", "from", "for_seconds"},
                 "numeric_state": {"kind", "entity_id", "above", "below", "for_seconds"}, "interval": {"kind", "seconds"}}
    if set(trigger) - permitted[kind]: raise ValueError("触发器包含未支持字段")
    if kind in {"state", "numeric_state"}:
        ids = trigger.get("entity_id")
        ids = ids if isinstance(ids, list) else [ids]
        if not ids or len(ids) > 20 or any(eid not in home["entities"] for eid in ids): raise ValueError("触发器实体不存在")
        if kind == "numeric_state" and (len(ids) != 1 or not ("above" in trigger or "below" in trigger)): raise ValueError("数值触发器需要单一实体和阈值")
        for key in ("above", "below"):
            if key in trigger and (isinstance(trigger[key], bool) or not isinstance(trigger[key], (int, float)) or not np.isfinite(trigger[key])): raise ValueError("阈值必须是有限数值")
        if "above" in trigger and "below" in trigger and trigger["above"] >= trigger["below"]: raise ValueError("上下界顺序不合法")
        if kind == "state" and not isinstance(trigger.get("to"), str): raise ValueError("state触发器需要字符串to")
    if kind == "time" and not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", str(trigger.get("at", ""))): raise ValueError("at必须为HH:MM")
    if kind == "interval" and (type(trigger.get("seconds")) is not int or trigger["seconds"] <= 0): raise ValueError("轮询秒数必须为正整数")
    if "for_seconds" in trigger and (type(trigger["for_seconds"]) is not int or not 0 <= trigger["for_seconds"] <= 86400): raise ValueError("持续时间必须为0到86400的整数")
    tree = parse_script(spec["script"])
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and re.match(r"^(sensor|binary_sensor|switch|light|input_select)\.", node.value):
            if node.value not in home["entities"]: raise ValueError("脚本引用不存在的实体：" + node.value)
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "hass.services.call":
            if len(node.args) != 3: raise ValueError("hass.services.call需要三个位置参数")
            domain, service = node.args[:2]
            if isinstance(domain, ast.Constant) and isinstance(service, ast.Constant):
                if (domain.value, service.value) not in {("switch", "turn_on"), ("switch", "turn_off"), ("light", "turn_on"), ("light", "turn_off"), ("notify", "demo")}:
                    raise ValueError(f"不存在的服务：{domain.value}.{service.value}")
    return {"schema": "passed", "entity_references": "passed", "syntax": "passed"}


def run_case(spec, case, initial=None):
    """中文：重放确定性事件，比较最终目标、调用数与无关设备保持情况。"""
    data = deepcopy(initial or make_home())
    for eid, state in case.get("initial", {}).items(): data["entities"][eid]["state"] = state
    before = deepcopy(data["entities"])
    home = Home(data); engine = Engine(home, spec)
    for item in case["steps"]: engine.step(item["time"], item["states"])
    states_ok = all(home.data["entities"][eid]["state"] == state for eid, state in case["expected"].items())
    calls_ok = len(home.calls) == case["calls"]
    input_entities = {eid for item in case["steps"] for eid in item["states"]}
    allowed = set(case["expected"]) | input_entities
    unexpected = [eid for eid in before if eid not in allowed and home.data["entities"][eid] != before[eid]]
    return {"passed": states_ok and calls_ok and not unexpected, "states_ok": states_ok,
            "call_count_ok": calls_ok, "unexpected_changes": unexpected, "calls": home.calls,
            "context_calls": home.context_calls, "trace": engine.trace,
            "final_states": {eid: x["state"] for eid, x in home.data["entities"].items()},
            "memory": engine.memory}


class Pipeline:
    """中文：从用户需求到可审阅候选的端到端流水线，结果保留每阶段证据。"""

    def __init__(self, provider):
        """中文：复用索引；模型提供者独立注入，便于区分真实生成和离线回归。"""
        self.provider = provider
        self.retriever = Retriever()

    def generate(self, query, case=None, inject_error=False):
        """中文：检索、压缩、生成、静态/执行验证及最多两次反馈纠错。"""
        started = time.perf_counter()
        home = make_home()
        examples, retrieval = self.retriever.search(query)
        context = retrieve_context(query, examples, home)
        raw, compact = [], []
        for item in examples:
            script = "# 专家规则说明：" + item["description"] + "\n# 四层目标：" + item["taxonomy"] + "\n" + item["rule"]["script"]
            raw.append({"id": item["id"], "description": item["description"], "trigger": item["rule"]["trigger"], "script": script})
            compact.append({"id": item["id"], "trigger": item["rule"]["trigger"], "script": compress_code(script)})
        original_text = json.dumps(raw, ensure_ascii=False, indent=2)
        compressed_text = json.dumps(compact, ensure_ascii=False, separators=(",", ":"))
        user = "用户原始需求：" + query + "\n专家示例（压缩）：" + compressed_text + "\n家庭上下文：" + json.dumps(context, ensure_ascii=False)
        attempts, previous, feedback = [], None, None
        for index in range(3):
            try:
                candidate, meta = self.provider.generate(SYSTEM, user, case=case, feedback=feedback, previous=previous)
            except Exception as exc:
                attempts.append({"attempt": index + 1, "error": type(exc).__name__ + ": " + str(exc)})
                raise RuntimeError("生成请求失败：" + type(exc).__name__ + ": " + str(exc)) from exc
            if inject_error and index == 0:
                candidate["script"] += '\nhass.services.call("switch", "nonexistent", {"entity_id": "' + list(home["entities"])[1] + '"})'
            record = {"attempt": index + 1, "candidate": deepcopy(candidate), "model": meta,
                      "fault_injected": bool(inject_error and index == 0)}
            try:
                checks = validate_rule(candidate, home)
                probe = run_case(candidate, demo_cases()[case], home) if case else None
                record["validation"] = checks
                if probe is not None: record["behavior_test"] = {k: probe[k] for k in ("passed", "states_ok", "call_count_ok", "unexpected_changes")}
                attempts.append(record)
                result = {"id": uuid.uuid4().hex[:12], "query": query, "case": case,
                    "provider": self.provider.name, "status": "pending_review", "rule": candidate,
                    "retrieval": retrieval, "context": context,
                    "compression": {"raw_chars": len(original_text), "compact_chars": len(compressed_text),
                        "saved_ratio": round(1 - len(compressed_text) / len(original_text), 4),
                        "metric": "字符数，非真实token数", "ast_equivalence": True},
                    "prompt": {"system": SYSTEM, "user": user}, "attempts": attempts,
                    "behavior_test": probe, "pipeline_seconds": round(time.perf_counter() - started, 4)}
                return result
            except Exception as exc:
                feedback = type(exc).__name__ + ": " + str(exc)
                record["error"] = feedback; attempts.append(record); previous = candidate
        return {"query": query, "provider": self.provider.name, "status": "rejected", "attempts": attempts,
                "retrieval": retrieval, "context": context, "error": feedback}
