"""中文：对预先选择的14个原版任务执行一轮SAGE与DeepSeek验证，原始断言、失败和轨迹全部保留。"""
from pathlib import Path
from types import SimpleNamespace
from copy import deepcopy
import argparse
import os
import sys
import json
import time
import traceback
import subprocess
import importlib.metadata
import requests
from common import ROOT, UPSTREAM, load, save, digest, stamp

CASES = ['turn_on_tv','get_current_channel','turn_on_bedside_light','dim_fireplace_lamp',
         'lower_tv_volume','setup_lights_for_dinner','make_it_cozy_in_bedroom','put_on_something_funny',
         'put_the_game_on_amal','turn_off_tvs_turn_on_fireplace_light','room_too_bright',
         'frige_door_light','turn_on_bedroom_light_dishwasherstate','increase_volume_with_dishwasher_on']


def traced_setup(device_state, coord_config):
    """中文：记录题目真正送入模拟后端的初始状态，不把评分断言给模型。"""
    folder = Path(os.environ['SAGE_OUTPUT'])/'cases'/os.environ['SAGE_CASE']
    save(folder/'initial_state.json',deepcopy(device_state),'原版测试完成初始条件设置后交给setup的实际设备状态；预期仍只在上游断言中。')
    return _original_setup(device_state,coord_config)


def traced_execute(self, command):
    """中文：记录原始用户请求及条件触发后交回Agent的后续请求，不替换其决策。"""
    from sage.testing.fake_requests import db
    folder = Path(os.environ['SAGE_OUTPUT'])/'cases'/os.environ['SAGE_CASE']/'top_requests'
    before = deepcopy(db.get_device_state(self.config.global_config.test_id))
    started = time.perf_counter()
    response = _original_execute(self,command)
    after = deepcopy(db.get_device_state(self.config.global_config.test_id))
    save(folder/(f'request_{len(list(folder.glob("request_*.json")))+1:03}.json'),
         {'command':command,'response':response,'before':before,'after':after,'seconds':time.perf_counter()-started},
         '原版顶层Agent的一次真实execute调用，条件触发后的后续调用单独编号。没有预设工具顺序。')
    return response


def aggregate(output, results, plan):
    """中文：汇总全部固定分母、模型token用量、CLIP与召回次数，失败不从分母移除。"""
    calls = [load(p) for p in (output/'raw_calls').glob('call_*.json') if '_transport' not in p.stem]
    totals = {key:sum((r.get('response',{}).get('usage') or {}).get(key,0) for r in calls)
              for key in ['prompt_tokens','completion_tokens','total_tokens']}
    value = {'time':stamp(),'passed':sum(r['passed'] for r in results),'completed':len(results),'planned':len(plan['cases']),
             'results':results,'model_calls':len(calls),'usage':totals,
             'length_caps':sum(r.get('response',{}).get('choices',[{}])[0].get('finish_reason')=='length' for r in calls),
             'clip_decisions':len(list((output/'cases').rglob('decision_*.json'))),
             'retrieval_calls':len(list((output/'cases').rglob('retrieval/*.json')))}
    save(output/'summary.json',value,'固定14题原版验证汇总，直接使用原版测试断言。完成数与计划数分开，失败、模型调用和图片检索均保留。')
    return value


def run_case(name, config, output, fake, testcases):
    """中文：每题从原版快照重置，调用原测试函数，并导出所有前后状态、HTTP记录和代码。"""
    from sage.testing.testing_utils import get_base_device_state,current_save_dir
    from sage.smartthings.persistent_command_tools import code_registry
    code_registry.clear()
    state = deepcopy(get_base_device_state())
    os.environ['SAGE_CASE'] = name
    current_save_dir[0] = output/'cases'
    current_save_dir[0].mkdir(parents=True,exist_ok=True)
    initial_ids = {r['test_id'] for r in fake.db.db['device_state'].find({})}
    started = time.perf_counter()
    record = {'case':name,'tags':testcases.get_test_challenges(name),'passed':False,'started':stamp()}
    try:
        getattr(testcases,name)(state,config)
        record['passed'] = True
    except Exception as exc:
        record.update(error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
    record['seconds'] = round(time.perf_counter()-started,3)
    states = [r for r in fake.db.db['device_state'].find({}) if r['test_id'] not in initial_ids]
    record['state_records'] = states
    record['api_logs'] = [item for row in states for item in fake.db.get_test_logs(row['test_id'])]
    record['registered_code'] = deepcopy(code_registry)
    save(output/'cases'/name/'result.json',record,'调用原版测试函数后的实际结果、最终模拟状态、原始API操作和模型生成的条件代码。测试预期来自上游函数断言，模型不读取断言。')
    print('CASE DONE',name,record['passed'],record.get('error',''),flush=True)
    return record


def main():
    """中文：先冻结任务清单与源码，再启动原条件服务，单线程执行原码避免全局test_id串题。"""
    global _original_setup, _original_execute
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',default=str(ROOT/'outputs/run_v1'))
    parser.add_argument('--smoke',action='store_true')
    parser.add_argument('--smoke-persistence',action='store_true')
    args = parser.parse_args()
    output = Path(args.output).resolve()
    if (output/'plan.json').exists():
        raise ValueError('输出已有冻结计划，请换新output，保留上次运行')
    output.mkdir(parents=True,exist_ok=True)
    os.environ['SAGE_OUTPUT'] = str(output)
    os.environ['SAGE_SQLITE'] = str(output/'states.sqlite')
    from runtime import bootstrap
    fake = bootstrap()
    import torch
    torch.set_num_threads(6)
    from sage.base import BaseConfig,GlobalConfig
    from sage.coordinators.sage_coordinator import SAGECoordinatorConfig
    from sage.coordinators.sage_coordinator import SAGECoordinator
    from sage.testing import testcases
    _original_setup = testcases.setup
    testcases.setup = traced_setup
    _original_execute = SAGECoordinator.execute
    SAGECoordinator.execute = traced_execute
    from deepseek_model import DeepSeekChat
    assert not (args.smoke and args.smoke_persistence)
    names = ['turn_on_tv'] if args.smoke else (['frige_door_light'] if args.smoke_persistence else CASES)
    for name in names:
        assert hasattr(testcases,name),name
    plan = {'time':stamp(),'cases':names,'upstream_hashes':{str(p.relative_to(UPSTREAM)):digest(p) for p in UPSTREAM.rglob('*.py')},
            'data_hashes':{str(p.relative_to(UPSTREAM)):digest(p) for p in [UPSTREAM/'data/memory_data/large_memory_bank.json',UPSTREAM/'sage/testing/device_state0.pkl',UPSTREAM/'external_api_docs/cached_test_docmanager.json']},
            'adapter_hashes':{p.name:digest(p) for p in ROOT.glob('*.py')},
            'model':'现有DeepSeek配置，全部GPT入口替换','max_tokens':1800,'temperature':0,'max_model_calls_per_case':40,
            'selected_before_results':True,'google_enabled':False,'weather_enabled':False,'human_interaction':False,
            'state_backend':'SQLite WAL替换Mongo；fake_requests与测试断言仍用原码',
            'retrieval_backend':'真实MiniLM＋精确余弦替换Chroma',
            'clip':'原版ViT-B-32/laion2b_s34b_b79k、原6张照片、原相似度与名词过滤',
            'prompt_compatibility':'澄清ReAct完成时只输出Final Answer，无任务答案或固定工具顺序；详见deepseek_model.py',
            'condition_runtime':'原10秒轮询，工作进程仅加载存储与fake_requests；reset同时重启轮询进程',
            'packages':{p:importlib.metadata.version(p) for p in ['langchain','openai','torch','open-clip-torch','sentence-transformers','transformers','pydantic']}}
    save(output/'plan.json',plan,'在任何本轮模型作答前固定选题、配置、源码与数据哈希。简化验证不冒充原论文完整50题结果。')
    BaseConfig.global_config = GlobalConfig(condition_server_url='http://127.0.0.1:18097',docmanager_cache_path=UPSTREAM/'external_api_docs/cached_test_docmanager.json')
    coord = SAGECoordinatorConfig(single_llm_config=True,enable_google=False,enable_memory_updating=False,enable_human_interaction=False)
    coord.tool_configs = tuple(t for t in coord.tool_configs if t.name!='weather_tool')
    config = SimpleNamespace(coordinator_config=coord,evaluator_llm=DeepSeekChat(),trigger_servers=(('condition','http://127.0.0.1:18097'),))
    server_log = (output/'condition_server.log').open('w',encoding='utf-8')
    server = subprocess.Popen([sys.executable,'-u',str(ROOT/'serve_conditions.py')],env=os.environ.copy(),stdout=server_log,stderr=subprocess.STDOUT,
                              creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
    results = []
    try:
        for _ in range(90):
            if server.poll() is not None:
                raise RuntimeError('条件服务启动失败，见condition_server.log')
            try:
                if requests.get('http://127.0.0.1:18097/check_triggers',timeout=1).ok:
                    break
            except requests.RequestException:
                pass
            time.sleep(1)
        else:
            raise RuntimeError('条件服务未在预期时间启动')
        for name in names:
            results.append(run_case(name,config,output,fake,testcases))
            aggregate(output,results,plan)
    finally:
        # 中文：仅回收本轮服务进程及其Windows子进程，保留数据库和全部日志。
        if os.name=='nt':
            subprocess.run(['taskkill','/PID',str(server.pid),'/T','/F'],capture_output=True)
        else:
            server.terminate()
        server_log.close()
    value = aggregate(output,results,plan)
    save(output/'integrity.json',{'upstream_unchanged':all(digest(UPSTREAM/name)==sha for name,sha in plan['upstream_hashes'].items()),
                                 'data_unchanged':all(digest(UPSTREAM/name)==sha for name,sha in plan['data_hashes'].items()),
                                 'all_planned_cases_attempted':len(results)==len(names)},'结束时核查原版Python源码与冻结材料没有被修改。')
    print('COMPLETE',value['passed'],len(names),'calls',value['model_calls'],flush=True)


if __name__ == '__main__':
    main()
