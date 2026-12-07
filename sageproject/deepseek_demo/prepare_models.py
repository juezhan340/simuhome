"""中文：从固定官方HuggingFace仓库下载原模型文件并验证LFS哈希，避免旧Hub客户端下载停滞。"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests
import hashlib
import time
from common import ROOT, save, digest


def fetch(repository, filename, target, expected=None):
    """中文：流式保存固定官方文件，打印进度；下载完成后核对元数据给出的SHA256。"""
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists() and (not expected or digest(target)==expected):
        return {'filename':filename,'bytes':target.stat().st_size,'sha256':digest(target),'verified_lfs':bool(expected),'cached':True}
    url=f'https://huggingface.co/{repository}/resolve/main/{filename}'
    partial=target.with_name(target.name+'.partial')
    with requests.get(url,stream=True,timeout=(15,60)) as response:
        response.raise_for_status()
        count=0
        with partial.open('wb') as output:
            for chunk in response.iter_content(1024*1024):
                output.write(chunk)
                count+=len(chunk)
                if count//(50*1024*1024)!=(count-len(chunk))//(50*1024*1024):
                    print(filename,round(count/2**20,1),'MiB',flush=True)
    actual=digest(partial)
    if expected and actual!=expected:
        raise ValueError('官方LFS哈希与下载文件不一致：'+filename)
    partial.replace(target)
    return {'repository':repository,'filename':filename,'bytes':count,'sha256':actual,'verified_lfs':bool(expected),'cached':False}


def main():
    """中文：仅获取本次使用的CLIP与MiniLM，不下载训练数据或替换模型类型。"""
    clip_repo='laion/CLIP-ViT-B-32-laion2B-s34B-b79K'
    mini_repo='sentence-transformers/all-MiniLM-L6-v2'
    info={}
    for repo in [clip_repo,mini_repo]:
        response=requests.get('https://huggingface.co/api/models/'+repo,params={'blobs':'true'},timeout=30)
        response.raise_for_status()
        info[repo]=response.json()
    sha={repo:{row['rfilename']:(row.get('lfs') or {}).get('sha256') for row in obj['siblings']} for repo,obj in info.items()}
    jobs=[(clip_repo,'open_clip_pytorch_model.bin',ROOT/'cache/clip_model.bin',sha[clip_repo].get('open_clip_pytorch_model.bin'))]
    for name in ['modules.json','config_sentence_transformers.json','sentence_bert_config.json','config.json',
                 'tokenizer_config.json','special_tokens_map.json','tokenizer.json','vocab.txt','1_Pooling/config.json','model.safetensors']:
        jobs.append((mini_repo,name,ROOT/'cache/minilm'/name,sha[mini_repo].get(name)))
    rows=[]
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures=[pool.submit(fetch,*job) for job in jobs]
        for future in futures:
            rows.append(future.result())
    save(ROOT/'outputs/preflight_v1/model_provenance.json',{'revisions':{r:o['sha'] for r,o in info.items()},'files':rows},
         '原版CLIP与MiniLM的官方仓库版本、文件大小和SHA256；大权重已核对官方LFS哈希。小配置文件记录实际哈希。')
    print('MODELS DOWNLOADED AND VERIFIED',flush=True)


if __name__=='__main__':
    main()
