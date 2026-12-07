"""中文：受限JSON动作执行、确认门以及宿主管理的带时间衰减偏好记忆。"""
from copy import deepcopy
from contextlib import closing
from pathlib import Path
import json
import math
import sqlite3
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer

DEVICES = ['living_room_light', 'bedroom_light', 'living_room_heater', 'bedroom_heater',
           'living_room_ac', 'bedroom_ac', 'living_room_television', 'coffee_maker',
           'air_purifier', 'bedroom_blinds', 'robot_vacuum', 'front_door_lock']


def initial_world():
    """中文：使用12个二元设备，状态on/off分别表示设备能力的激活／停用。"""
    return {name: {'status': 'off'} for name in DEVICES}


def validate_action(action):
    """中文：动作只能修改已有设备的二元status，不接受脚本、变量或新接口。"""
    if not isinstance(action, dict) or not action:
        raise ValueError('Action必须为非空设备状态JSON对象')
    for name, value in action.items():
        if name not in DEVICES:
            raise ValueError('设备不存在：' + str(name))
        if not isinstance(value, dict) or set(value) != {'status'} or value['status'] not in {'on', 'off'}:
            raise ValueError('设备只允许status=on/off：' + name)
    return deepcopy(action)


def execute(world, action):
    """中文：完整校验后一次提交，记录前后状态，不让部分非法动作先行落地。"""
    action = validate_action(action)
    after = deepcopy(world)
    after.update(action)
    return {'before': deepcopy(world), 'after': after, 'actions': action, 'changed': [x for x in action if world[x] != after[x]]}


class Confirmation:
    """中文：模糊提议先存待确认；确认、纠正、拒绝均只能消费一次。"""

    def __init__(self):
        """中文：每次交互建立独立确认状态，不共享待执行动作。"""
        self.pending = None
        self.consumed = False

    def propose(self, action):
        """中文：保存已校验提议，此时不修改设备状态。"""
        self.pending = validate_action(action)

    def resolve(self, decision, corrected=None):
        """中文：拒绝返回空；纠正仍经同一校验；无提议或重复确认明确报错。"""
        if self.pending is None or self.consumed:
            raise ValueError('没有可消费的待确认提议')
        if decision not in {'approve', 'correct', 'reject'}:
            raise ValueError('未知确认决定')
        result = None if decision == 'reject' else validate_action(corrected if decision == 'correct' else self.pending)
        self.consumed = True
        return result


class PreferenceMemory:
    """中文：仅保存已确认动作，按归一化意图的向量相似度和时间衰减预测设备状态。"""

    def __init__(self, path):
        """中文：每个方法、用户和场景使用独立SQLite数据库，避免记忆串组。"""
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY, user TEXT, intent TEXT, day REAL, action TEXT)')
            db.commit()
        self.vectorizer = HashingVectorizer(analyzer='char', ngram_range=(2, 4), n_features=512, alternate_sign=False, norm='l2')

    def add(self, user, intent, day, confirmed_action):
        """中文：调用方只能在确认并执行成功后写入本轮反馈。"""
        action = validate_action(confirmed_action)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute('INSERT INTO feedback(user,intent,day,action) VALUES(?,?,?,?)', (user, intent.lower().strip(), day, json.dumps(action)))
            db.commit()

    def predict(self, user, intent, day, mode='weighted'):
        """中文：只读取当前时刻之前的已确认反馈，不读取将来的用户偏好表。"""
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute('SELECT id,intent,day,action FROM feedback WHERE user=? AND day<? ORDER BY id', (user, day)).fetchall()
        if not rows:
            return None, {'hit': False, 'reason': '没有历史反馈'}
        vectors = self.vectorizer.transform([intent.lower().strip()] + [row[1] for row in rows])
        similarities = (vectors[1:] @ vectors[0].T).toarray().ravel()
        eligible = [(row, float(s)) for row, s in zip(rows, similarities) if s >= 0.45]
        eligible.sort(key=lambda x: (x[1], x[0][2], x[0][0]), reverse=True)
        eligible = eligible[:10]
        if not eligible:
            return None, {'hit': False, 'reason': '低于相似度阈值0.45'}
        if mode == 'recent':
            row, s = max(eligible, key=lambda x: (x[0][2], x[0][0]))
            return json.loads(row[3]), {'hit': True, 'selected_ids': [row[0]], 'similarities': [s]}
        sums, weights, selected = {}, {}, []
        for row, similarity in eligible:
            weight = similarity ** 3 * math.exp(-0.1 * (day - row[2]))
            selected.append({'id': row[0], 'similarity': similarity, 'day': row[2], 'weight': weight})
            for device, state in json.loads(row[3]).items():
                sums[device] = sums.get(device, 0) + weight * (state['status'] == 'on')
                weights[device] = weights.get(device, 0) + weight
        probs = {name: sums[name] / weights[name] for name in sums}
        return {name: {'status': 'on' if probability >= 0.5 else 'off'} for name, probability in probs.items()}, {'hit': True, 'selected': selected, 'probabilities': probs}
