"""中文：将HomeGenii轻量流水线接到真正的HA自动化和官方python_script运行时。"""

import ast
from copy import deepcopy
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
from zoneinfo import ZoneInfo

import requests
import websocket

from core import Retriever, compress_code, stamp, write_json


ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path('D:/homeassistant/config')
SCRIPT_NAME = 'homegenii_native_night'
RULE_ID = 'homegenii_native_night_v1'
EVENT = 'homegenii_native_request'
DONE = 'homegenii_native_completed'
PM10 = 'sensor.simuhome_living_room_pm10'
DEVICES = {
    'switch.simuhome_living_room_tv': 'living_room_tv',
    'switch.simuhome_living_room_main_light': 'living_room_main_light',
    'switch.simuhome_living_room_side_light': 'living_room_side_light',
    'switch.simuhome_living_room_purifier': 'living_room_purifier',
}
QUERY = ('每天23点关闭客厅电视和主灯，开启侧灯；读取客厅PM10，超过阈值则开净化器，'
         '否则关净化器。默认阈值75；也允许专用演示事件传入不同阈值，以便立即验收两个分支。')
SYSTEM = '''你生成可直接由Home Assistant官方automation与python_script执行的两份产物，只返回JSON。
不重复：每个结论只说一次；不要汇报过程、不要emoji或无关总结。
字段严格为intent(中文字符串)、plan(中文字符串列表)、automation(HA原生配置对象)、script(Python字符串)。
automation只能有alias/triggers/conditions/actions/mode；mode=single；conditions=[]。
triggers严格包含两个：{"trigger":"time","at":"23:00:00"} 和
{"trigger":"event","event_type":"homegenii_native_request"}。
actions严格只有[{"action":"python_script.homegenii_native_night"}]。宿主会补充参数和验收事件。
脚本使用HA内置hass、data、output、logger。不使用devices、memory、home或任何示例里的虚构实体。
脚本先用for遍历电视和主灯实体并关闭，再开启侧灯，再读PM10；unknown/unavailable或没有对象时记录警告并跳过净化器。
有效PM10用float转换；threshold=float(data.get("threshold",75))，严格大于才开启，否则关闭。
调用hass.services.call("switch","turn_off"或"turn_on",{"entity_id":...},blocking=True)。
只使用上下文里的四个开关与一个PM10实体；不修改传感器，不调用其他设备。
脚本不import、不定义函数、不while、不异常处理、不推导式、不动态执行；使用赋值、for、if/elif/else、字典、列表。
只准调用hass.states.get、hass.services.call、data.get、float和logger.warning。
output需要包含pm10(有效时float，无效时原值或None)、threshold(float)、purifier_service(turn_on/turn_off/skipped)。
每个逻辑模块至少一行中文注释。专家示例仅提供思路，真实上下文优先。'''


def explain(path, text):
    """中文：代码或配置落盘时同时保存同名中文解释。"""
    Path(path).with_suffix('.中文.md').write_text(
        f'最后修改：{stamp()}（Asia/Shanghai）\n\n{text}\n', encoding='utf-8')


class HA:
    """中文：读取当前HA、订阅原生完成事件，并独立回读SimuHome。"""

    def __init__(self):
        """中文：凭据只在进程内使用，不进入运行记录。"""
        self.base = 'http://127.0.0.1:8123'
        self.sim = 'http://127.0.0.1:8000'
        self.token = (ROOT / '_secrets/ha_token.txt').read_text(encoding='utf-8-sig').strip()
        self.session = requests.Session()
        self.session.headers['Authorization'] = 'Bearer ' + self.token

    def request(self, method, route, body=None):
        """中文：只记录状态码，不把鉴权信息带入异常或文件。"""
        response = self.session.request(method, self.base + route, json=body, timeout=40)
        if not response.ok:
            raise RuntimeError(f'HA {method} {route}: HTTP {response.status_code}: {response.text[:1000]}')
        return response.json()

    def states(self):
        """中文：取得当前HA实体快照，生成上下文及确认部署后的自动化。"""
        return {x['entity_id']: x for x in self.request('GET', '/api/states')}

    def call(self, domain, service, data=None):
        """中文：使用HA已注册服务执行动作；验证阶段不直接操作模拟器。"""
        return self.request('POST', f'/api/services/{domain}/{service}', data or {})

    def connect(self):
        """中文：先认证并订阅完成事件，保证触发前已有独立观察者。"""
        ws = websocket.create_connection('ws://127.0.0.1:8123/api/websocket', timeout=30)
        try:
            if json.loads(ws.recv())['type'] != 'auth_required':
                raise RuntimeError('HA WebSocket未要求认证')
            ws.send(json.dumps({'type': 'auth', 'access_token': self.token}))
            if json.loads(ws.recv())['type'] != 'auth_ok':
                raise RuntimeError('HA WebSocket认证失败')
            ws.send(json.dumps({'id': 1, 'type': 'subscribe_events', 'event_type': DONE}))
            answer = json.loads(ws.recv())
            if not answer.get('success'): raise RuntimeError('完成事件订阅失败')
            return ws
        except Exception:
            ws.close()
            raise

    def pair(self, entity_id):
        """中文：同时检查HA实体状态和SimuHome物理模型属性。"""
        state = self.request('GET', '/api/states/' + entity_id)['state']
        response = requests.get(self.sim + f'/api/devices/{DEVICES[entity_id]}/attributes/1/OnOff/OnOff', timeout=8)
        response.raise_for_status()
        return {'ha': state, 'simuhome': response.json()['data']}

    def wait_pair(self, entity_id, expected):
        """中文：轮询直到HA和模拟器都达到同一预期，超时即失败。"""
        deadline = time.monotonic() + 12
        while time.monotonic() < deadline:
            pair = self.pair(entity_id)
            if pair == {'ha': expected, 'simuhome': expected == 'on'}: return pair
            time.sleep(0.2)
        raise RuntimeError(f'{entity_id}双端回读不符，预期{expected}，实际{pair}')


def validate_native(candidate, context):
    """中文：在部署前限制完整产物、触发器和脚本可调用能力，拒绝未知实体或运行时。"""
    if not isinstance(candidate, dict) or set(candidate) != {'intent', 'plan', 'automation', 'script'}:
        raise ValueError('必须且仅包含intent/plan/automation/script')
    if not isinstance(candidate['intent'], str) or not isinstance(candidate['plan'], list) or not all(isinstance(x, str) for x in candidate['plan']):
        raise ValueError('意图和计划类型错误')
    config = candidate['automation']
    if not isinstance(config, dict) or set(config) != {'alias', 'triggers', 'conditions', 'actions', 'mode'}:
        raise ValueError('automation结构错误')
    if not isinstance(config['alias'], str) or not config['alias'].strip(): raise ValueError('alias为空')
    expected = [{'trigger': 'time', 'at': '23:00:00'}, {'trigger': 'event', 'event_type': EVENT}]
    if sorted(config['triggers'], key=str) != sorted(expected, key=str): raise ValueError('必须包含23点和专用事件两种原生触发')
    if config['conditions'] != [] or config['mode'] != 'single': raise ValueError('conditions或mode不符')
    if config['actions'] != [{'action': 'python_script.' + SCRIPT_NAME}]: raise ValueError('actions只能调用目标原生脚本')
    source = candidate['script']
    if not isinstance(source, str) or len(source) > 14000: raise ValueError('脚本类型或大小错误')
    tree = ast.parse(source)
    forbidden = (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef, ast.While, ast.Try,
                 ast.With, ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.Delete)
    allowed_calls = {'hass.states.get', 'hass.services.call', 'data.get', 'float', 'logger.warning'}
    service_calls = 0
    for node in ast.walk(tree):
        if isinstance(node, forbidden): raise ValueError('原生演示不允许语法：' + type(node).__name__)
        if isinstance(node, ast.Name) and (node.id.startswith('_') or node.id in {'devices', 'memory', 'home'}):
            raise ValueError('禁止未知运行时或私有名字：' + node.id)
        if isinstance(node, ast.Attribute) and node.attr.startswith('_'): raise ValueError('禁止私有属性')
        if isinstance(node, ast.Call):
            name = ast.unparse(node.func)
            if name not in allowed_calls: raise ValueError('禁止调用：' + name)
            if name == 'hass.services.call':
                service_calls += 1
                if len(node.args) != 3 or not isinstance(node.args[0], ast.Constant) or node.args[0].value != 'switch':
                    raise ValueError('仅允许switch的三个位置参数服务调用')
                if not isinstance(node.args[1], ast.Constant) or node.args[1].value not in {'turn_on', 'turn_off'}:
                    raise ValueError('服务名必须为固定turn_on或turn_off')
                if len(node.keywords) != 1 or node.keywords[0].arg != 'blocking' or not isinstance(node.keywords[0].value, ast.Constant) or node.keywords[0].value.value is not True:
                    raise ValueError('必须blocking=True以观察异常')
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and re.match(r'^(switch|sensor|light|binary_sensor)\.', node.value):
            if node.value not in context: raise ValueError('实体不在真实上下文：' + node.value)
    if service_calls == 0: raise ValueError('脚本缺少真实设备服务调用')
    return {'schema': 'passed', 'entities': 'passed', 'restricted_calls': 'passed'}


def official_compile(source):
    """中文：在实际HA容器内使用同一版本的RestrictedPython编译器检查生成脚本。"""
    program = ('import json,sys\nfrom RestrictedPython import compile_restricted_exec\n'
               'r=compile_restricted_exec(sys.stdin.read(),filename="homegenii_native_night.py")\n'
               'print(json.dumps({"errors":r.errors,"warnings":r.warnings}))')
    result = subprocess.run(['docker', 'exec', '-i', 'homeassistant', 'python', '-c', program],
                            input=source, text=True, encoding='utf-8', capture_output=True, timeout=30)
    if result.returncode: raise RuntimeError('HA容器编译进程失败：' + result.stderr[:500])
    checked = json.loads(result.stdout)
    if checked['errors']: raise ValueError('官方编译检查失败：' + str(checked['errors']))
    return checked


def ensure_integration(ha, output):
    """中文：首次部署时补齐官方集成，先备份和校验配置，再重启并确认实际加载。"""
    config = ha.request('GET', '/api/config')
    record = {'already_loaded': 'python_script' in config['components'], 'ha_version': config['version']}
    if not record['already_loaded']:
        path = CONFIG / 'configuration.yaml'
        original = path.read_bytes()
        backup = path.with_name('configuration.yaml.homegenii_backup_' + str(time.time_ns()))
        backup.write_bytes(original)
        record['backup_path'] = str(backup)
        try:
            source = original.decode('utf-8-sig')
            if not re.search(r'^python_script\s*:', source, re.M):
                path.write_text(source + '\n# HomeGenii official Python Scripts integration.\npython_script:\n', encoding='utf-8')
            (CONFIG / 'python_scripts').mkdir(exist_ok=True)
            record['config_check'] = ha.request('POST', '/api/config/core/check_config', {})
            if record['config_check'].get('result') != 'valid': raise ValueError('HA配置检查不通过')
        except Exception:
            path.write_bytes(original)
            raise
        subprocess.run(['docker', 'restart', 'homeassistant'], check=True, capture_output=True, timeout=45)
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            try:
                config = ha.request('GET', '/api/config')
                if 'python_script' in config['components']: break
            except (requests.RequestException, RuntimeError):
                pass
            time.sleep(1)
        else: raise RuntimeError('HA重启后未加载python_script；原始配置备份保留在' + str(backup))
    services = ha.request('GET', '/api/services')
    record['loaded'] = 'python_script' in config['components']
    record['services'] = [list(x['services']) for x in services if x['domain'] == 'python_script']
    write_json(Path(output) / 'integration.json', record, '官方python_script集成安装与发现状态')
    return record


def generate_native(provider, ha, inject_error=False, output=None):
    """中文：保留规则检索、实际上下文、语义压缩和最多三轮真实模型生成检查纠错。"""
    states = ha.states()
    context = {eid: {'state': states[eid]['state'], 'name': states[eid]['attributes'].get('friendly_name', eid)}
               for eid in [*DEVICES, PM10]}
    if any(v['state'] in {'unknown', 'unavailable'} for v in context.values()):
        raise RuntimeError('真实上下文中存在不可用实体，停止部署')
    examples, routing = Retriever().search(QUERY)
    raw = json.dumps(examples, ensure_ascii=False, indent=2)
    compact = [{'description': x['description'], 'script': compress_code(x['rule']['script'])} for x in examples]
    compact_text = json.dumps(compact, ensure_ascii=False, separators=(',', ':'))
    user = '用户需求：' + QUERY + '\n真实HA实体：' + json.dumps(context, ensure_ascii=False) + '\n检索示例：' + compact_text
    attempts, previous, feedback = [], None, None
    result = {'query': QUERY, 'provider': provider.name, 'context': context, 'retrieval': routing,
              'compression': {'raw_chars': len(raw), 'compact_chars': len(compact_text), 'ast_equivalence': True},
              'prompt': {'system': SYSTEM, 'user': user}, 'attempts': attempts}
    for index in range(3):
        candidate, meta = provider.generate(SYSTEM, user, feedback=feedback, previous=previous)
        if inject_error and index == 0:
            candidate['script'] += '\nhass.services.call("switch","nonexistent", {"entity_id":"switch.simuhome_living_room_tv"},blocking=True)\n'
        record = {'attempt': index + 1, 'candidate': deepcopy(candidate), 'model': meta,
                  'fault_injected': inject_error and index == 0}
        attempts.append(record)
        try:
            record['validation'] = validate_native(candidate, context)
            record['official_compile'] = official_compile(candidate['script'])
            result.update(candidate=candidate, status='validated_pending_approval')
            if output: write_json(Path(output) / 'generation.json', result, '原生HA真实模型生成与纠错记录')
            return result
        except (ValueError, SyntaxError) as exc:
            feedback = type(exc).__name__ + ': ' + str(exc)
            record['error'] = feedback
            previous = candidate
            if output: write_json(Path(output) / 'generation.json', result, '原生HA真实模型生成与纠错记录')
    raise RuntimeError('三轮生成均未通过原生检查：' + str(feedback))


def deploy_native(ha, generation, output, approved):
    """中文：记录批准后安装两个独立产物，用官方reload与automation配置入口加载。"""
    if not approved: raise ValueError('未批准，不部署；先运行生成，再审核candidate.json和script.py')
    candidate = generation['candidate']
    validate_native(candidate, generation['context'])
    official_compile(candidate['script'])
    config = ha.request('GET', '/api/config')
    if 'python_script' not in config['components']: raise RuntimeError('尚未启用官方python_script集成')
    output = Path(output)
    approval = {'approved': True, 'time': stamp(), 'scope': '仅本机四个SimuHome开关',
                'script_sha256': hashlib.sha256(candidate['script'].encode('utf-8')).hexdigest()}
    write_json(output / 'approval.json', approval, '部署批准记录')
    # 中文：使用唯一的项目专用名字；已安装版本先备份，保留回退依据。
    scripts = CONFIG / 'python_scripts'
    scripts.mkdir(exist_ok=True)
    target = scripts / (SCRIPT_NAME + '.py')
    if target.exists():
        backup = output / 'previous_script.py'
        backup.write_bytes(target.read_bytes())
        explain(backup, '此前已部署脚本的备份；本轮验收记录会标明是否替换。')
    source = '# 中文：由HomeGenii轻量流水线生成，交由HA官方python_script执行。\n' + candidate['script']
    target.write_text(source, encoding='utf-8')
    explain(target, '输入：data.threshold，默认75。输出：PM10、阈值与净化器动作。职责：夜间开关与空气分支；由官方automation调用。')
    (output / 'script.py').write_text(source, encoding='utf-8')
    explain(output / 'script.py', '这是实际部署脚本的副本。输入、输出及逐段逻辑见源码中文注释；运行时为HA官方python_script。')
    ha.call('python_script', 'reload')
    services = ha.request('GET', '/api/services')
    if not any(x['domain'] == 'python_script' and SCRIPT_NAME in x['services'] for x in services):
        raise RuntimeError('官方reload后仍未发现目标脚本服务')
    automation = deepcopy(candidate['automation'])
    # 中文：框架只注入参数传递和完成事件，不替换模型生成的控制脚本与触发器。
    automation['actions'][0].update(data={
        'threshold': "{{ trigger.event.data.threshold | default(75) if trigger.platform == 'event' else 75 }}"},
        response_variable='native_result')
    automation['actions'].append({'event': DONE, 'event_data': {
        'run_id': "{{ trigger.event.data.run_id | default('scheduled') if trigger.platform == 'event' else 'scheduled' }}",
        'result': '{{ native_result }}'}})
    automation['initial_state'] = False
    # 中文：演示规则安装后默认关闭，验收窗口临时启用，结束恢复关闭，避免夜间影响现有家庭。
    existing = ha.session.get(ha.base + '/api/config/automation/config/' + RULE_ID, timeout=10)
    if existing.ok: write_json(output / 'previous_automation.json', existing.json(), '此前自动化备份')
    elif existing.status_code != 404: raise RuntimeError('读取已有自动化失败：' + str(existing.status_code))
    write_json(output / 'automation.json', automation, '实际部署到HA的产物1自动化配置')
    ha.request('POST', '/api/config/automation/config/' + RULE_ID, automation)
    deadline = time.monotonic() + 25
    while time.monotonic() < deadline:
        found = [v for v in ha.states().values() if v['entity_id'].startswith('automation.') and str(v['attributes'].get('id')) == RULE_ID]
        if found: break
        time.sleep(0.3)
    else: raise RuntimeError('自动化配置写入后未加载成HA实体')
    entity = found[0]['entity_id']
    installed = {'ha_version': config['version'], 'official_integration': 'python_script',
                 'script_service': 'python_script.' + SCRIPT_NAME, 'script_path': str(target),
                 'automation_config_id': RULE_ID, 'automation_entity': entity, 'initial_state': found[0]['state'],
                 'script_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                 'automation_readback': ha.request('GET', '/api/config/automation/config/' + RULE_ID)}
    write_json(output / 'deployment.json', installed, 'HA原生双产物部署与服务发现证据')
    return installed


def verify_native(ha, deployment, output):
    """中文：通过原生事件触发自动化，检查脚本响应、四设备双端状态，最终逐一恢复。"""
    result = {'trigger_method': 'HA原生事件总线，未调用automation.trigger，未直接调用生成脚本',
              'runs': [], 'passed': False, 'restored': {}, 'output': str(output)}
    original = {eid: ha.pair(eid) for eid in DEVICES}
    result['before'] = original
    if any(x['ha'] not in {'on', 'off'} or x['simuhome'] != (x['ha'] == 'on') for x in original.values()):
        raise RuntimeError('初始HA与SimuHome不一致，未执行验收')
    sensor_before = ha.request('GET', '/api/states/' + PM10)
    result['sensor_before'] = sensor_before
    entity = deployment['automation_entity']
    observer = ha.connect()
    try:
        ha.call('automation', 'turn_on', {'entity_id': entity})
        pm = float(sensor_before['state'])
        # 中文：固定75测试默认分支，再用真实读数两侧的阈值覆盖开、关和等于边界；不伪造传感器。
        for index, threshold in enumerate([None, pm - 1, pm, pm + 1]):
            chosen = 75 if threshold is None else threshold
            expected_service = 'turn_on' if pm > chosen else 'turn_off'
            expected = {eid: ('on' if eid.endswith('side_light') else 'off') for eid in DEVICES}
            expected['switch.simuhome_living_room_purifier'] = 'on' if expected_service == 'turn_on' else 'off'
            # 中文：每轮把四台设备设成预期反面，防止已有状态导致假阳性。
            for eid, state in expected.items():
                baseline = 'off' if state == 'on' else 'on'
                ha.call('switch', 'turn_' + baseline, {'entity_id': eid})
                ha.wait_pair(eid, baseline)
            before = {eid: ha.pair(eid) for eid in DEVICES}
            run_id = f'native-{time.time_ns()}-{index}'
            event_data = {'run_id': run_id}
            if threshold is not None: event_data['threshold'] = threshold
            started = time.perf_counter()
            ha.request('POST', '/api/events/' + EVENT, event_data)
            deadline = time.monotonic() + 35
            while time.monotonic() < deadline:
                message = json.loads(observer.recv())
                if message.get('type') == 'event' and message['event']['data'].get('run_id') == run_id:
                    completed = message['event']; break
            else: raise RuntimeError('未收到本轮原生脚本完成事件')
            response = completed['data']['result']
            if not isinstance(response, dict) or response.get('pm10') != pm or response.get('threshold') != chosen or response.get('purifier_service') != expected_service:
                raise RuntimeError('脚本响应与真实传感器和阈值不符：' + str(response))
            after = {eid: ha.wait_pair(eid, state) for eid, state in expected.items()}
            result['runs'].append({'run_id': run_id, 'event_input': event_data, 'pm10': pm,
                'threshold': chosen, 'before': before, 'expected': expected, 'after': after,
                'completed_event': completed, 'passed': True, 'seconds': round(time.perf_counter() - started, 4),
                'automation_state': ha.request('GET', '/api/states/' + entity)})
            write_json(Path(output) / 'native_verification.json', result, '原生事件到HA脚本再到SimuHome的四轮验收')
        sensor_after = ha.request('GET', '/api/states/' + PM10)
        result['sensor_after'] = sensor_after
        if sensor_after['state'] != sensor_before['state']: raise RuntimeError('验收期间传感器读数发生变化，结果需重测')
        result['passed'] = True
    except Exception as exc:
        result['error'] = type(exc).__name__ + ': ' + str(exc)
        raise
    finally:
        observer.close()
        # 中文：先停用演示规则，再独立恢复每台设备；某一台失败不跳过其余设备的恢复。
        try:
            ha.call('automation', 'turn_off', {'entity_id': entity, 'stop_actions': True})
        except Exception as exc:
            result['disable_error'] = str(exc); result['passed'] = False
        for eid, pair in original.items():
            try:
                ha.call('switch', 'turn_' + pair['ha'], {'entity_id': eid})
                result['restored'][eid] = ha.wait_pair(eid, pair['ha'])
            except Exception as exc:
                result['restored'][eid] = {'error': str(exc)}; result['passed'] = False
        result['automation_final'] = ha.request('GET', '/api/states/' + entity)
        write_json(Path(output) / 'native_verification.json', result, '原生事件到HA脚本再到SimuHome的四轮验收')
    return result


def verify_native_clock(ha, deployment, output):
    """中文：临时把本条规则调到约12秒后，等待HA真实时钟触发，再还原23点配置与设备。"""
    entity = deployment['automation_entity']
    config = ha.request('GET', '/api/config/automation/config/' + RULE_ID)
    original = {eid: ha.pair(eid) for eid in DEVICES}
    if any(x['ha'] not in {'on', 'off'} or x['simuhome'] != (x['ha'] == 'on') for x in original.values()):
        raise RuntimeError('定时验收初始设备状态不一致')
    pm = float(ha.request('GET', '/api/states/' + PM10)['state'])
    expected = {eid: ('on' if eid.endswith('side_light') else 'off') for eid in DEVICES}
    expected['switch.simuhome_living_room_purifier'] = 'on' if pm > 75 else 'off'
    record = {'passed': False, 'before': original, 'restored': {}, 'trigger_method': 'HA真实time触发器；不发送触发事件，不调用automation.trigger'}
    observer = ha.connect()
    try:
        for eid, target in expected.items():
            baseline = 'off' if target == 'on' else 'on'
            ha.call('switch', 'turn_' + baseline, {'entity_id': eid})
            ha.wait_pair(eid, baseline)
        record['baseline'] = {eid: ha.pair(eid) for eid in DEVICES}
        scheduled = (datetime.now(ZoneInfo('Asia/Shanghai')) + timedelta(seconds=12)).replace(microsecond=0)
        temporary = deepcopy(config)
        temporary['triggers'] = [{'trigger': 'time', 'at': scheduled.strftime('%H:%M:%S')}]
        ha.request('POST', '/api/config/automation/config/' + RULE_ID, temporary)
        # 中文：配置入口会异步reload，等待新配置完成加载后才启用，避免启用旧实体。
        time.sleep(1)
        ha.call('automation', 'turn_on', {'entity_id': entity})
        record['scheduled_local'] = scheduled.isoformat()
        write_json(Path(output) / 'clock_verification.json', record, 'HA真实时钟调度与双端设备验收')
        while True:
            message = json.loads(observer.recv())
            if message.get('type') == 'event' and message['event']['data'].get('run_id') == 'scheduled':
                completed = message['event']; break
        response = completed['data']['result']
        if response != {'pm10': pm, 'threshold': 75.0, 'purifier_service': 'turn_on' if pm > 75 else 'turn_off'}:
            raise RuntimeError('时间触发脚本响应不符')
        record['completed_event'] = completed
        record['after'] = {eid: ha.wait_pair(eid, state) for eid, state in expected.items()}
        record['automation_triggered'] = ha.request('GET', '/api/states/' + entity)
        record['passed'] = True
    except Exception as exc:
        record['error'] = type(exc).__name__ + ': ' + str(exc)
        raise
    finally:
        observer.close()
        try:
            ha.call('automation', 'turn_off', {'entity_id': entity, 'stop_actions': True})
            ha.request('POST', '/api/config/automation/config/' + RULE_ID, config)
            record['restored_automation'] = ha.request('GET', '/api/config/automation/config/' + RULE_ID)
        except Exception as exc:
            record['restore_config_error'] = str(exc); record['passed'] = False
        for eid, pair in original.items():
            try:
                ha.call('switch', 'turn_' + pair['ha'], {'entity_id': eid})
                record['restored'][eid] = ha.wait_pair(eid, pair['ha'])
            except Exception as exc:
                record['restored'][eid] = {'error': str(exc)}; record['passed'] = False
        record['automation_final'] = ha.request('GET', '/api/states/' + entity)
        write_json(Path(output) / 'clock_verification.json', record, 'HA真实时钟调度与双端设备验收')
    return record
