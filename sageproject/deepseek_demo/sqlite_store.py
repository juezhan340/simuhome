"""中文：用SQLite实现本次测试用到的Mongo集合接口，原版设备模拟和评分逻辑保持使用原代码。"""
from pathlib import Path
from types import SimpleNamespace
from copy import deepcopy
import os
import sqlite3
import json


def connection():
    """中文：每次操作独立连接，支持原版主进程与条件轮询子进程共享状态。"""
    path = Path(os.environ['SAGE_SQLITE'])
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=30)
    con.execute('PRAGMA journal_mode=WAL')
    con.execute('CREATE TABLE IF NOT EXISTS documents (id INTEGER PRIMARY KEY, namespace TEXT, body TEXT)')
    return con


def matches(document, query):
    """中文：本轮只支持上游测试使用的等值查询，遇到复杂运算直接报错。"""
    for key, value in (query or {}).items():
        if key.startswith('$') or isinstance(value, dict):
            raise ValueError('本次SQLite适配不支持复杂Mongo查询')
        if document.get(key) != value:
            return False
    return True


class Collection:
    """中文：提供设备状态和HTTP操作日志所需的最小集合操作。"""

    def __init__(self, namespace):
        """中文：不同数据库和集合通过命名空间隔离。"""
        self.namespace = namespace

    def create_index(self, *args, **kwargs):
        """中文：小规模验证无需Mongo索引，保留调用兼容。"""
        return None

    def insert_one(self, value):
        """中文：原样保存设备操作日志，返回插入记录ID。"""
        with connection() as con:
            cursor = con.execute('INSERT INTO documents(namespace,body) VALUES (?,?)',
                                 (self.namespace,json.dumps(value,default=str)))
            return SimpleNamespace(inserted_id=cursor.lastrowid)

    def insert_many(self, values, **kwargs):
        """中文：兼容批量插入，本轮不使用真实电视节目数据库。"""
        return [self.insert_one(value) for value in values]

    def find(self, query=None):
        """中文：只返回当前集合中符合等值条件的文档。"""
        with connection() as con:
            rows = con.execute('SELECT body FROM documents WHERE namespace=? ORDER BY id',(self.namespace,)).fetchall()
        return [doc for row in rows if matches(doc:=json.loads(row[0]),query)]

    def find_one(self, query=None):
        """中文：返回首个匹配的设备状态记录。"""
        return next(iter(self.find(query)), None)

    def find_one_and_replace(self, query, replacement, upsert=False):
        """中文：事务内替换整份设备状态，避免轮询读到半次写入。"""
        with connection() as con:
            con.execute('BEGIN IMMEDIATE')
            rows = con.execute('SELECT id,body FROM documents WHERE namespace=? ORDER BY id',(self.namespace,)).fetchall()
            for row_id, body in rows:
                if matches(doc:=json.loads(body), query):
                    con.execute('UPDATE documents SET body=? WHERE id=?',(json.dumps(replacement,default=str),row_id))
                    return doc
            if upsert:
                con.execute('INSERT INTO documents(namespace,body) VALUES (?,?)',(self.namespace,json.dumps(replacement,default=str)))
        return None


class Database:
    """中文：数据库只组织集合名称，不连接网络MongoDB。"""

    def __init__(self, name):
        """中文：保留上游各数据库命名。"""
        self.name = name

    def __getitem__(self, name):
        """中文：返回按数据库和集合名隔离的SQLite集合。"""
        return Collection(self.name+'/'+name)

    def create_collection(self, name, **kwargs):
        """中文：集合按首次插入创建，省略服务器专用配置。"""
        return self[name]


class Client:
    """中文：替换pymongo.MongoClient这一处基础设施入口。"""

    def __init__(self, *args, **kwargs):
        """中文：初始化本地存储，不读取传入的网络Mongo地址。"""
        with connection():
            pass

    def __getitem__(self, name):
        """中文：返回指定数据库的轻量适配对象。"""
        return Database(name)
