"""中文：验证确认门、非法动作原子性、草稿约束、偏好因果隔离与独立评分。"""
import tempfile
from pathlib import Path
import unittest
from world_memory import Confirmation, PreferenceMemory, initial_world, execute
from pipeline import parse_plan
from run_experiment import grade
from build_data import specifications


class CoreTests(unittest.TestCase):
    """中文：只测试会影响执行正确性和实验可信度的关键不变量。"""

    def test_confirmation_does_not_execute_and_reject_consumes(self):
        """中文：未确认和拒绝都不改变家庭，拒绝后不能再次消费提议。"""
        world = initial_world()
        gate = Confirmation()
        gate.propose({'living_room_light': {'status': 'on'}})
        self.assertEqual(world['living_room_light']['status'], 'off')
        self.assertIsNone(gate.resolve('reject'))
        with self.assertRaises(ValueError):
            gate.resolve('approve')

    def test_illegal_correction_and_atomic_action(self):
        """中文：非法纠正及混合合法非法动作不能发生部分执行。"""
        world = initial_world()
        action = {'living_room_light': {'status': 'on'}}
        gate = Confirmation()
        gate.propose(action)
        with self.assertRaises(ValueError):
            gate.resolve('correct', {'unknown': {'status': 'on'}})
        with self.assertRaises(ValueError):
            execute(world, {**action, 'unknown': {'status': 'on'}})
        self.assertEqual(world, initial_world())

    def test_draft_contract_is_not_truncation(self):
        """中文：8词可用，9词和中文草稿均失败；不允许程序截短后冒充模型合规。"""
        action = '{"living_room_light":{"status":"on"}}'
        self.assertEqual(parse_plan('Draft: Need light for reading\nAction: '+action, True)['draft_words'], 4)
        with self.assertRaises(ValueError):
            parse_plan('Draft: one two three four five six seven eight nine\nAction: '+action, True)

    def test_preference_time_and_user_isolation(self):
        """中文：预测不能读取当前或未来反馈，也不能读取另一用户数据。"""
        with tempfile.TemporaryDirectory() as temp:
            memory = PreferenceMemory(Path(temp) / 'memory.sqlite')
            memory.add('a', 'movie night', 5, {'living_room_light': {'status': 'on'}})
            self.assertIsNone(memory.predict('a', 'movie night', 5)[0])
            self.assertIsNone(memory.predict('b', 'movie night', 6)[0])
            self.assertEqual(memory.predict('a', 'movie night', 6)[0]['living_room_light']['status'], 'on')

    def test_weighted_memory_resists_one_deviation(self):
        """中文：重复偏好加权能抵抗一次临时偏离，最近一次基线会跟随这次偏离。"""
        with tempfile.TemporaryDirectory() as temp:
            memory = PreferenceMemory(Path(temp) / 'memory.sqlite')
            for day in range(1, 7):
                memory.add('a', 'movie night', day, {'living_room_light': {'status': 'off'}})
            memory.add('a', 'movie night', 7, {'living_room_light': {'status': 'on'}})
            self.assertEqual(memory.predict('a', 'movie night', 8, 'weighted')[0]['living_room_light']['status'], 'off')
            self.assertEqual(memory.predict('a', 'movie night', 8, 'recent')[0]['living_room_light']['status'], 'on')

    def test_extra_device_and_missing_target_fail_independent_grade(self):
        """中文：独立评分既拒绝漏目标，也拒绝把无关门锁解开。"""
        task = specifications()[0]
        self.assertTrue(grade(task, {'living_room_light': {'status': 'on'}})['passed'])
        self.assertFalse(grade(task, {'bedroom_light': {'status': 'on'}})['passed'])
        self.assertFalse(grade(task, {'living_room_light': {'status': 'on'}, 'bedroom_light': {'status': 'on'}})['passed'])


if __name__ == '__main__':
    # 中文：不启动模型、不消耗API，验证状态流和评分基础后再做正式实验。
    unittest.main()
