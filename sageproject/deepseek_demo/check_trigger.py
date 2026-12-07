"""中文：重放预检中真实生成的条件函数，独立验证后台跨进程触发链，不调用模型。"""
import os
import sys
import time
import subprocess
import requests
from common import ROOT, load, save


def main():
    """中文：从关闭切换至打开，要求原版HTTP条件服务在原测试15秒窗口内返回动作。"""
    output=ROOT/'outputs/trigger_contract_v1'
    output.mkdir(parents=True,exist_ok=True)
    os.environ['SAGE_OUTPUT']=str(output)
    os.environ['SAGE_SQLITE']=str(output/'states.sqlite')
    from runtime import bootstrap
    fake=bootstrap(worker=True)
    source=load(ROOT/'outputs/smoke_persistence_v1/cases/frige_door_light/result.json')
    row=source['state_records'][0]
    state=row['device_state']
    fridge='51f02f33-4b43-11bf-2a6d-e7b5cf5be0ee'
    state[fridge]['cooler']['contactSensor']['contact']['value']='closed'
    fake.db.set_device_state(row['test_id'],state)
    call=load(ROOT/'outputs/smoke_persistence_v1/raw_calls/call_00014.json')
    text=call['response']['choices'][0]['message']['content']
    import json
    condition=json.JSONDecoder().raw_decode(text.split('Action Input:',1)[1].strip())[0]
    log=(output/'server.log').open('w',encoding='utf-8')
    proc=subprocess.Popen([sys.executable,'-u',str(ROOT/'serve_conditions.py')],stdout=log,stderr=subprocess.STDOUT,
                          creationflags=subprocess.CREATE_NO_WINDOW)
    base='http://127.0.0.1:18097'
    try:
        for _ in range(30):
            try:
                if requests.get(base+'/check_triggers',timeout=1).ok: break
            except requests.RequestException: pass
            time.sleep(1)
        requests.post(base+'/add_condition',json={'code':source['registered_code'],'condition':condition},timeout=5).raise_for_status()
        started=time.perf_counter()
        state[fridge]['cooler']['contactSensor']['contact']['value']='open'
        fake.db.set_device_state(row['test_id'],state)
        trigger=[]
        while time.perf_counter()-started<15:
            trigger=requests.get(base+'/check_triggers',timeout=2).json()
            if trigger: break
            time.sleep(.5)
        result={'passed':bool(trigger),'seconds':round(time.perf_counter()-started,3),'trigger':trigger,
                'source':'smoke_persistence_v1真实模型生成代码','original_poll_seconds':10,'test_wait_seconds':15}
        save(output/'result.json',result,'独立基础设施检查：重放实际生成条件，从关闭切到打开，不调用模型，不评分设备执行。')
        print(result)
        assert trigger,'条件服务没有在原测试窗口内返回'
    finally:
        subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True)
        log.close()


if __name__=='__main__':
    main()
