"""中文：以AST解释器执行受限增强TAP脚本，并提供虚拟时间触发器。"""

import ast
import operator
from copy import deepcopy
from types import SimpleNamespace


ALLOWED = (ast.Module, ast.Expr, ast.Assign, ast.AugAssign, ast.If, ast.For,
           ast.Name, ast.Load, ast.Store, ast.Constant, ast.List, ast.Tuple, ast.Dict,
           ast.Subscript, ast.Attribute, ast.Call, ast.keyword, ast.BinOp, ast.UnaryOp,
           ast.BoolOp, ast.Compare, ast.IfExp, ast.Pass, ast.Add, ast.Sub, ast.Mult,
           ast.Div, ast.Mod, ast.And, ast.Or, ast.Not, ast.USub, ast.UAdd, ast.Eq,
           ast.NotEq, ast.Gt, ast.GtE, ast.Lt, ast.LtE, ast.In, ast.NotIn, ast.Is, ast.IsNot)


def parse_script(code):
    """中文：限制语法、私有属性与调用目标；始终不使用eval或exec。"""
    if not isinstance(code, str) or len(code) > 15000:
        raise ValueError("script必须为不超过15000字符的字符串")
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED):
            raise ValueError(f"不支持的脚本语法：{type(node).__name__}")
        if isinstance(node, ast.Name) and node.id.startswith("_"):
            raise ValueError("禁止私有名称")
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            raise ValueError("禁止私有属性")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id not in {"float", "int", "str", "len", "sum", "min", "max", "abs", "round"}:
                raise ValueError("未注册的函数：" + node.func.id)
    return tree


class Home:
    """中文：模拟家庭状态与服务调用，所有通知和天气均为本地fixture。"""

    def __init__(self, data):
        """中文：复制输入，防止测试脚本污染调用者的原始数据。"""
        self.data = deepcopy(data)
        self.calls = []
        self.context_calls = []

    def state(self, eid):
        """中文：返回类似HA State的只读快照，未知实体立即报错。"""
        if eid not in self.data["entities"]:
            raise ValueError("不存在的实体：" + str(eid))
        item = self.data["entities"][eid]
        return SimpleNamespace(state=item["state"], attributes=deepcopy(item["attributes"]))

    def weather(self):
        """中文：模拟外部天气API；返回来源标记，绝不声称调用真实天气服务。"""
        self.context_calls.append({"adapter": "weather", "source": "demo_fixture"})
        return deepcopy(self.data["weather"])

    def call(self, domain, service, data):
        """中文：校验参数并更新本地状态，调用记录供独立验收使用。"""
        if not isinstance(data, dict):
            raise ValueError("服务参数必须是对象")
        if domain == "notify" and service == "demo":
            if set(data) != {"message"} or not isinstance(data["message"], str):
                raise ValueError("演示通知仅接受字符串message")
        elif domain in {"switch", "light"} and service in {"turn_on", "turn_off"}:
            if set(data) != {"entity_id"}:
                raise ValueError("开关动作仅接受entity_id")
            eid = data["entity_id"]
            self.state(eid)
            if self.data["entities"][eid]["domain"] != domain:
                raise ValueError("实体与动作domain不匹配")
            self.data["entities"][eid]["state"] = "on" if service == "turn_on" else "off"
        else:
            raise ValueError(f"未知服务：{domain}.{service}")
        self.calls.append({"domain": domain, "service": service, "data": deepcopy(data)})


class Interpreter:
    """中文：预算受控的语法树解释器；这不是通用Python沙箱或HA原生运行时。"""

    def __init__(self, home, memory, event, budget=5000):
        """中文：仅注入本地代理、设备清单、规则记忆及事件，禁止文件与网络访问。"""
        self.home, self.budget = home, budget
        self.env = {"hass": SimpleNamespace(states=SimpleNamespace(get=home.state),
                    services=SimpleNamespace(call=home.call)), "home": home,
                    "memory": memory, "event": event,
                    "devices": [dict(v, entity_id=k) for k, v in home.data["entities"].items()],
                    "float": float, "int": int, "str": str, "len": len, "sum": sum,
                    "min": min, "max": max, "abs": abs, "round": round}

    def step(self):
        """中文：每个AST节点消耗一步，限制巨大循环等资源消耗。"""
        self.budget -= 1
        if self.budget < 0:
            raise ValueError("脚本执行预算耗尽")

    def expr(self, n):
        """中文：解释表达式，仅允许已注册函数和有限代理属性。"""
        self.step()
        if isinstance(n, ast.Constant): return n.value
        if isinstance(n, ast.Name):
            if n.id not in self.env: raise ValueError("未定义变量：" + n.id)
            return self.env[n.id]
        if isinstance(n, (ast.List, ast.Tuple)): return [self.expr(x) for x in n.elts]
        if isinstance(n, ast.Dict): return {self.expr(k): self.expr(v) for k, v in zip(n.keys, n.values)}
        if isinstance(n, ast.Subscript): return self.expr(n.value)[self.expr(n.slice)]
        if isinstance(n, ast.Attribute):
            obj = self.expr(n.value)
            if isinstance(obj, SimpleNamespace) and n.attr in vars(obj): return getattr(obj, n.attr)
            if isinstance(obj, dict) and n.attr == "get": return obj.get
            if obj is self.home and n.attr == "weather": return self.home.weather
            raise ValueError("未开放的属性：" + n.attr)
        if isinstance(n, ast.Call):
            fn = self.expr(n.func)
            return fn(*[self.expr(x) for x in n.args], **{x.arg: self.expr(x.value) for x in n.keywords})
        if isinstance(n, ast.BinOp):
            ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
                   ast.Div: operator.truediv, ast.Mod: operator.mod}
            a, b = self.expr(n.left), self.expr(n.right)
            if isinstance(n.op, ast.Mult) and (isinstance(a, (str, list)) or isinstance(b, (str, list))):
                raise ValueError("禁止容器倍增")
            value = ops[type(n.op)](a, b)
            if isinstance(value, (str, list)) and len(value) > 10000: raise ValueError("结果过大")
            return value
        if isinstance(n, ast.UnaryOp):
            return {ast.Not: operator.not_, ast.USub: operator.neg, ast.UAdd: operator.pos}[type(n.op)](self.expr(n.operand))
        if isinstance(n, ast.BoolOp):
            result = None
            for x in n.values:
                result = self.expr(x)
                if isinstance(n.op, ast.And) and not result: return result
                if isinstance(n.op, ast.Or) and result: return result
            return result
        if isinstance(n, ast.Compare):
            ops = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Gt: operator.gt,
                   ast.GtE: operator.ge, ast.Lt: operator.lt, ast.LtE: operator.le,
                   ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b,
                   ast.Is: operator.is_, ast.IsNot: operator.is_not}
            left = self.expr(n.left)
            for op, right_node in zip(n.ops, n.comparators):
                right = self.expr(right_node)
                if not ops[type(op)](left, right): return False
                left = right
            return True
        if isinstance(n, ast.IfExp): return self.expr(n.body if self.expr(n.test) else n.orelse)
        raise ValueError("不支持的表达式：" + type(n).__name__)

    def assign(self, target, value):
        """中文：只允许变量赋值及规则memory字典写入。"""
        if isinstance(target, ast.Name):
            if target.id in {"hass", "home", "devices", "memory", "event"}: raise ValueError("禁止覆盖运行环境")
            self.env[target.id] = value
        elif isinstance(target, ast.Subscript) and isinstance(target.value, ast.Name) and target.value.id == "memory":
            self.env["memory"][self.expr(target.slice)] = value
        else: raise ValueError("不支持的赋值目标")

    def block(self, statements):
        """中文：执行条件、有限列表遍历与赋值；不支持导入、无限循环或动态执行。"""
        for n in statements:
            self.step()
            if isinstance(n, ast.Expr): self.expr(n.value)
            elif isinstance(n, ast.Assign):
                value = self.expr(n.value)
                for target in n.targets: self.assign(target, value)
            elif isinstance(n, ast.If): self.block(n.body if self.expr(n.test) else n.orelse)
            elif isinstance(n, ast.For):
                items = self.expr(n.iter)
                if not isinstance(items, (list, tuple)) or len(items) > 200: raise ValueError("遍历对象必须为短列表")
                for item in items:
                    self.step(); self.assign(n.target, item); self.block(n.body)
            elif isinstance(n, ast.Pass): pass
            else: raise ValueError("不支持的语句：" + type(n).__name__)

    def run(self, code):
        """中文：从静态检查后的AST开始解释，并返回剩余预算。"""
        self.block(parse_script(code).body)
        return self.budget


class Engine:
    """中文：以离散虚拟时间执行时间、状态、阈值、持续时间和轮询触发器。"""

    def __init__(self, home, spec):
        """中文：初始状态仅作为基线，不将已有满足状态误认为新事件。"""
        self.home, self.spec = home, deepcopy(spec)
        self.time, self.pending, self.trace = 0, None, []
        self.fired_days, self.last_interval = set(), 0
        self.memory = self.home.data.setdefault("memory", {}).setdefault(spec["name"], {})

    def predicate(self, state):
        """中文：数值触发使用严格上下界，缺失或非法读数不满足。"""
        try: value = float(state)
        except (TypeError, ValueError): return False
        t = self.spec["trigger"]
        return ("above" not in t or value > t["above"]) and ("below" not in t or value < t["below"])

    def step(self, seconds, updates=None):
        """中文：先处理传感器变化与取消计时，再触发规则；脚本失败时整体回滚本地状态。"""
        if not isinstance(seconds, int) or seconds < self.time: raise ValueError("虚拟时间必须单调递增")
        updates = updates or {}
        before = {k: self.home.state(k).state for k in updates}
        for eid, value in updates.items():
            self.home.state(eid); self.home.data["entities"][eid]["state"] = str(value)
        t, events = self.spec["trigger"], []
        kind = t["kind"]
        if kind == "time":
            hour, minute = map(int, t["at"].split(":")); day = seconds // 86400
            at = day * 86400 + hour * 3600 + minute * 60
            if self.time < at <= seconds and day not in self.fired_days:
                events.append({"entity_id": None, "time": at}); self.fired_days.add(day)
        elif kind == "interval":
            slot = seconds // t["seconds"]
            if slot > self.last_interval:
                events.append({"entity_id": None, "time": seconds}); self.last_interval = slot
        else:
            ids = t["entity_id"] if isinstance(t["entity_id"], list) else [t["entity_id"]]
            for eid in ids:
                if eid not in updates or str(before[eid]) == str(updates[eid]): continue
                now = self.home.state(eid).state
                entered = (self.predicate(now) and not self.predicate(before[eid])) if kind == "numeric_state" else (now == t["to"] and ("from" not in t or before[eid] == t["from"]))
                event = {"entity_id": eid, "old_state": before[eid], "new_state": now, "time": seconds}
                if entered:
                    if t.get("for_seconds", 0): self.pending = (seconds + t["for_seconds"], event)
                    else: events.append(event)
                if self.pending and self.pending[1]["entity_id"] == eid:
                    valid = self.predicate(now) if kind == "numeric_state" else now == t["to"]
                    if not valid: self.pending = None
            if self.pending and seconds >= self.pending[0]:
                due, event = self.pending; events.append(dict(event, time=due)); self.pending = None
        self.time = seconds
        for event in events:
            snapshot, calls, memory = deepcopy(self.home.data), len(self.home.calls), deepcopy(self.memory)
            try:
                budget = Interpreter(self.home, self.memory, event).run(self.spec["script"])
                self.trace.append({"time": event["time"], "event": event, "calls": self.home.calls[calls:], "budget_left": budget})
            except Exception:
                self.home.data = snapshot; del self.home.calls[calls:]
                self.memory.clear(); self.memory.update(memory)
                self.home.data["memory"][self.spec["name"]] = self.memory
                raise
        return events
