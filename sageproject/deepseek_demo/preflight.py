"""中文：真实加载原版CLIP和MiniLM，并用预先指定的六张原照片检查图片消歧。"""
import os
import time
import json
import zipfile
import io
import requests
from common import ROOT, UPSTREAM, save, digest, stamp
from runtime import bootstrap

PROBES = [
    ('a lamp on a nightstand','22e11820-64fa-4bed-ad8f-f98ef66de298'),
    ('a light by the fireplace','571f0327-6507-4674-b9cf-fe68f7d9522d'),
    ('a lamp below a television','363f714d-e4fe-4052-a78c-f8c97542e709'),
    ('a light above a dining table','c4b4a179-6f75-48ed-a6b3-95080be6afc6'),
    ('a television by a plant','415228e4-456c-44b1-8602-70f98c67fba8'),
    ('a television above a wooden credenza','8e20883f-c444-4edf-86bf-64e74c1d70e2'),
]


def main():
    """中文：探针预期在调用模型之前冻结，所有失败保留，不按CLIP输出调整描述。"""
    bootstrap()
    import torch
    torch.set_num_threads(6)
    folder = ROOT/'outputs/preflight_v1'
    save(folder/'clip_probe_plan.json',{'queries':PROBES,'candidate_rule':'前4条只在4张灯图中选择，后2条只在2张电视图中选择，遵守原工具一次一种设备类型的约束',
                                     'images':{p.name:digest(p) for p in (UPSTREAM/'sage/testing/assets/images').glob('*.jpg')}},
         '在CLIP运行前固定的六条图片描述与人工核对预期；图片原样来自官方仓库。')
    import nltk
    nltk.data.path.insert(0,str(ROOT/'cache/nltk'))
    for category,resource in [('tokenizers','punkt_tab'),('taggers','averaged_perceptron_tagger_eng')]:
        # 中文：只预取两个固定官方数据包，不让下载器接受任意URL；解压前核对所有目标路径。
        destination = ROOT/'cache/nltk'/category
        if (destination/resource).exists():
            continue
        url = f'https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/{category}/{resource}.zip'
        response = requests.get(url,timeout=90)
        response.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
            for name in archive.namelist():
                assert (destination/name).resolve().is_relative_to(destination.resolve())
            archive.extractall(destination)
    from runtime import detector, embedding_model
    start = time.perf_counter()
    print('LOADING ORIGINAL CLIP ViT-B-32',flush=True)
    model = detector()
    results = []
    for index,(text,expected) in enumerate(PROBES):
        candidates=PROBES[:4] if index<4 else PROBES[4:]
        command = json.dumps({'devices':[d for _,d in candidates], 'disambiguation_information':text})
        actual = model.identify_device(command)
        results.append({'query':text,'expected':expected,'actual':actual,'passed':actual==expected})
        print('CLIP',text,actual,actual==expected,flush=True)
    print('LOADING ORIGINAL MiniLM',flush=True)
    embedding = embedding_model('sentence-transformers/all-MiniLM-L6-v2')
    vector = embedding.embed_query('turn on the lamp by the nightstand')
    save(folder/'models.json',{'time':stamp(),'clip_model':'ViT-B-32/laion2b_s34b_b79k','clip_device':model.device,
                             'clip_passed':sum(r['passed'] for r in results),'clip_total':len(results),'clip_results':results,
                             'embedding_model':'sentence-transformers/all-MiniLM-L6-v2','embedding_dimensions':len(vector),
                             'seconds':time.perf_counter()-start,'torch':torch.__version__},
         '原版CLIP及MiniLM的真实预检，含六条预先冻结的图片消歧结果。CPU实现未替换图片语义。')
    print('MODEL PREFLIGHT COMPLETE',flush=True)


if __name__ == '__main__':
    main()
