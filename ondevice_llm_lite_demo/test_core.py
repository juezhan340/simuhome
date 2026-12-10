"""中文：检查严格评分与去重边界，防止格式通过被误算成动作正确。"""
import unittest
from common import DATA, load, grade, compact, normalize_command


class ContractTests(unittest.TestCase):
    """中文：验证本实验判分与数据隔离的关键契约。"""

    def test_action_and_reply_separate(self):
        """中文：回复流畅但动作错误仍判错。"""
        expected = {'service': 'light.turn_on', 'device': 'light.kitchen', 'assistant': 'Turning it on.'}
        bad = dict(expected, service='light.turn_off', assistant='Of course, your light is on now.')
        self.assertFalse(grade(compact(bad), expected)['action_correct'])
        self.assertTrue(grade(compact(bad), expected)['reply_nonempty'])

    def test_no_silent_repair(self):
        """中文：围栏、非法JSON、缺字段、额外字段不能被评分程序偷偷修好。"""
        expected = {'service': 'light.turn_on', 'device': 'light.kitchen', 'assistant': 'Done.'}
        for bad in ['```json\n' + compact(expected) + '\n```', '{', '{}', compact(dict(expected, extra=True))]:
            self.assertFalse(grade(bad, expected)['action_correct'])

    def test_wrong_device(self):
        """中文：服务正确但实体错误不能算联合正确。"""
        expected = {'service': 'light.turn_on', 'device': 'light.kitchen', 'assistant': 'Done.'}
        self.assertFalse(grade(compact(dict(expected, device='light.bedroom')), expected)['action_correct'])

    def test_split_isolation(self):
        """中文：训练与验证、测试用户原句隔离，相关测试变体只在测试内部关联。"""
        train = {normalize_command(r['command']) for r in load(DATA / 'train.json')}
        validation = {normalize_command(r['command']) for r in load(DATA / 'validation.json')}
        test = {normalize_command(r['command']) for r in load(DATA / 'test.json')}
        self.assertFalse(train & (validation | test))
        self.assertFalse(validation & test)


if __name__ == '__main__':
    unittest.main()
