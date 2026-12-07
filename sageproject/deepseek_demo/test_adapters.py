"""中文：验证SQLite跨进程状态和原版条件边沿触发，不调用大模型。"""
from pathlib import Path
import os
import subprocess
import sys
import uuid
from common import ROOT, save
from runtime import bootstrap


def main():
    """中文：所有测试使用独立临时命名数据库，保留结果，不修改正式实验。"""
    os.environ['SAGE_SQLITE'] = str(ROOT/'outputs'/('contract_'+uuid.uuid4().hex+'.sqlite'))
    bootstrap(worker=True)
    from sqlite_store import Client
    from sage.utils.trigger_server import check_conditions
    collection = Client()['unit']['state']
    collection.find_one_and_replace({'test_id':'u'},{'test_id':'u','value':1},upsert=True)
    collection.find_one_and_replace({'test_id':'u'},{'test_id':'u','value':2},upsert=True)
    assert len(collection.find({'test_id':'u'}))==1
    code = 'from sqlite_store import Client; print(Client()["unit"]["state"].find_one({"test_id":"u"})["value"])'
    env = os.environ.copy()
    env['PYTHONPATH'] = str(ROOT)
    child = subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,check=True,env=env)
    assert child.stdout.strip()=='2'
    condition = {'function_name':'monitor','notify_when':True}
    registry = {'monitor':{'code_define':'def monitor():\n    return True','code_run':'monitor()','last_result':False}}
    first = check_conditions([condition],registry)
    repeated = check_conditions([condition],registry)
    registry['monitor']['code_define'] = 'def monitor():\n    return False'
    reset = check_conditions([condition],registry)
    registry['monitor']['code_define'] = 'def monitor():\n    return True'
    second = check_conditions([condition],registry)
    assert first==condition and repeated is None and reset is None and second==condition
    save(ROOT/'outputs/preflight_v1/contract_checks.json',{'sqlite_upsert_single_record':True,'cross_process_state_visible':True,
                                                        'original_condition_edge_trigger':True,'same_true_not_retriggered':True,'false_then_true_rearms':True},
         '原版触发函数与存储适配的真实独立检查，不调用模型、不表示任务准确率。')
    print('ADAPTER CONTRACTS PASS',flush=True)


if __name__ == '__main__':
    main()
