"""中文：仅在运行时适配原版SAGE的存储、模型入口和Windows路径，保留Agent与原测试逻辑。"""
from functools import lru_cache
from pathlib import Path
import os
import sys
import json
import numpy as np
from common import ROOT, UPSTREAM, OUT, save


def environment():
    """中文：只给本轮子进程设置配置，原始SmartThings和Google服务均不接入。"""
    os.environ['SMARTHOME_ROOT'] = UPSTREAM.as_posix()
    os.environ.setdefault('SAGE_OUTPUT',str(OUT))
    os.environ.setdefault('SAGE_SQLITE',str(OUT/'states.sqlite'))
    os.environ.setdefault('TRIGGER_SERVER_URL','127.0.0.1:18097')
    os.environ['MONGODB_SERVER_URL'] = 'sqlite-adapter-unused'
    for key in ['ANTHROPIC_API_KEY','OPENAI_API_KEY','OPENWEATHERMAP_API_KEY','SMARTTHINGS_API_TOKEN']:
        os.environ[key] = 'unused-offline-demo-placeholder'
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    os.environ['HF_HOME'] = str(ROOT/'cache/huggingface')
    os.environ['NLTK_DATA'] = str(ROOT/'cache/nltk')
    os.environ['CURL_CA_BUNDLE'] = ''
    sys.path.insert(0,str(UPSTREAM))


@lru_cache(maxsize=None)
def embedding_model(model_name):
    """中文：复用真实MiniLM模型，采用CPU编码并缓存，不以关键词规则替代语义嵌入。"""
    from langchain.embeddings import HuggingFaceEmbeddings
    local = ROOT/'cache/minilm'
    return HuggingFaceEmbeddings(model_name=str(local) if (local/'model.safetensors').exists() else model_name,
                                model_kwargs={'device':'cpu'},encode_kwargs={'normalize_embeddings':True})


class LightIndex:
    """中文：小规模用户记忆的精确余弦检索，用相同MiniLM向量替换Chroma服务。"""

    def __init__(self, documents, model):
        """中文：索引仅来自原版用户记忆，不读取测试题答案。"""
        self.documents = documents
        self.model = model
        self.vectors = np.array(model.embed_documents([d.page_content for d in documents]))
        self.vectors /= np.maximum(np.linalg.norm(self.vectors,axis=1,keepdims=True),1e-12)

    def similarity_search(self, query, k=5):
        """中文：返回原Document对象，并记录真实召回及相似度以便审查。"""
        vector = np.array(self.model.embed_query(query))
        vector /= max(np.linalg.norm(vector),1e-12)
        scores = self.vectors @ vector
        indices = np.argsort(-scores,kind='stable')[:k]
        folder = Path(os.environ['SAGE_OUTPUT'])/'cases'/os.getenv('SAGE_CASE','preflight')/'retrieval'
        path = folder/(f'query_{len(list(folder.glob("query_*.json")))+1:03}.json')
        save(path,{'query':query,'results':[{'text':self.documents[i].page_content,'score':float(scores[i])} for i in indices]},'MiniLM真实向量检索，数据来自原版用户历史，没有测试预期标签。')
        return [self.documents[i] for i in indices]


def vector_indexes(vectordb, documents, model, load=True):
    """中文：保留每用户隔离的检索语义，简化为内存精确余弦索引。"""
    return {name:LightIndex(rows,model) for name,rows in documents.items()}


@lru_cache(maxsize=1)
def detector():
    """中文：共享一份原版CLIP检测器，避免每个子工具重复加载相同权重。"""
    from sage.smartthings.device_disambiguation import VlmDeviceDetector
    import open_clip
    local=ROOT/'cache/clip_model.bin'
    if local.exists():
        original=open_clip.create_model_and_transforms

        def from_verified_local(model_name, pretrained, **kwargs):
            """中文：仅将原预训练标签指向已核对LFS哈希的同一份本地权重。"""
            if model_name=='ViT-B-32' and pretrained=='laion2b_s34b_b79k':
                pretrained=str(local)
            return original(model_name,pretrained=pretrained,**kwargs)

        open_clip.create_model_and_transforms=from_verified_local
    return VlmDeviceDetector(str(UPSTREAM/'sage/testing/assets/images'))


def image_files(self):
    """中文：修正原版以斜线拆Windows路径导致设备ID错误的问题，图像内容不改变。"""
    from PIL import Image
    return {p.stem:{'filepath':str(p),'image':Image.open(p).convert('RGB')} for p in sorted(Path(self.image_folder).glob('*.jpg'))}


def nouns(text):
    """中文：保留原版英文名词过滤，词性资源已在预检下载，运行时不重复下载。"""
    import nltk
    return ' '.join(word for word,pos in nltk.pos_tag(nltk.word_tokenize(text)) if pos[:2]=='NN')


def setup_detector(self, config):
    """中文：按原版测试照片初始化真实CLIP工具，复用模型以减少内存消耗。"""
    self.detector = detector()


def identify(self, command):
    """中文：调用原版图片消歧并保存候选设备、真实文本与选中ID。"""
    from sage.smartthings.device_disambiguation import VlmDeviceDetector
    selected = _original_identify(self,command)
    folder = Path(os.environ['SAGE_OUTPUT'])/'cases'/os.getenv('SAGE_CASE','preflight')/'clip'
    save(folder/(f'decision_{len(list(folder.glob("decision_*.json")))+1:03}.json'),
         {'input':command,'selected_device':selected,'candidate_count':len(json.loads(command).get('devices',[])),
          'nontrivial_visual_match':len(json.loads(command).get('devices',[]))>1,
          'model':'ViT-B-32/laion2b_s34b_b79k','device':self.device},
         '原版CLIP图片消歧的实际输入与输出，使用作者提供的6张照片，不把图片替换为设备名称描述。')
    return selected


def bootstrap(worker=False):
    """中文：任何原版模块导入前完成环境与存储适配，然后替换所有GPTConfig实例化入口。"""
    global _original_identify
    environment()
    import pymongo
    from sqlite_store import Client
    pymongo.MongoClient = Client
    import sage.testing.fake_requests as fake
    import sage.testing
    # 中文：原版生成代码引用testing.fake_requests，补上其包别名以保持原逻辑可执行。
    sys.modules['testing'] = sage.testing
    sys.modules['testing.fake_requests'] = fake
    # 中文：轮询进程只执行状态读取与条件函数，不加载LLM、向量库和深度学习依赖。
    if worker:
        return fake
    from sage.utils.llm_utils import GPTConfig
    from deepseek_model import DeepSeekChat
    GPTConfig.instantiate = instantiate_deepseek
    import sage.utils.common as common
    common.load_embedding_model = embedding_model
    import sage.retrieval.vectordb as vectors
    vectors.create_multiuser_vector_indexes = vector_indexes
    if not worker:
        import sage.smartthings.device_disambiguation as vision
        vision.VlmDeviceDetector.get_images = image_files
        vision.extract_nouns = nouns
        vision.DeviceDisambiguationTool.setup = setup_detector
        _original_identify = vision.VlmDeviceDetector.identify_device
        vision.VlmDeviceDetector.identify_device = identify
    return fake


def instantiate_deepseek(self):
    """中文：统一替换原码所有GPT配置，包括嵌套工具、用户Profiler和评价器。"""
    from deepseek_model import DeepSeekChat
    return DeepSeekChat()
