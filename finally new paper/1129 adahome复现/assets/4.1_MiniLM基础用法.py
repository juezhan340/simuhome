"""中文：把三个FAQ问题编码成向量，找出与新问题最相近的一条；不调用生成式LLM。"""

import argparse
import numpy as np
from sentence_transformers import SentenceTransformer


def main():
    """中文：加载现成模型，编码文本并计算归一化向量的点积，打印真实排序。"""
    parser = argparse.ArgumentParser(description='MiniLM基础语义匹配演示')
    parser.add_argument('--model', default='sentence-transformers/all-MiniLM-L6-v2')
    args = parser.parse_args()
    model = SentenceTransformer(args.model, device='cpu')
    texts = [
        'How can I reset my password?',
        'How do I change the delivery address?',
        'What will the weather be tomorrow?',
    ]
    query = 'I forgot my password. How can I get back into my account?'
    # 中文：归一化后，点积就是余弦相似度；查询与候选使用同一个模型。
    vectors = model.encode(texts, normalize_embeddings=True)
    query_vector = model.encode(query, normalize_embeddings=True)
    scores = vectors @ query_vector
    print(f'候选向量形状：{vectors.shape}；查询向量形状：{query_vector.shape}')
    for index in np.argsort(scores)[::-1]:
        print(f'{float(scores[index]):.6f} | {texts[index]}')
    print(f'最相近的一条：{texts[int(np.argmax(scores))]}')


if __name__ == '__main__':
    main()
