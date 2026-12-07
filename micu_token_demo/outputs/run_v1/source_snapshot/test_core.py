"""中文：在正式训练前验证切分、压缩边界、独立答案和反事实对照。"""
import unittest
from copy import deepcopy
from common import DATA, load, render, answer
from build_data import validate


class ContractTests(unittest.TestCase):
    """中文：覆盖会使整个实验失真的数据、提示和评分契约。"""

    @classmethod
    def setUpClass(cls):
        """中文：只读取冻结数据，不触发API或模型训练。"""
        cls.specs = load(DATA / 'specs.json')
        cls.parts = {s: load(DATA / (s+'.json')) for s in ['train', 'validation', 'test']}

    def test_split(self):
        """中文：训练与评测没有相同指令模板或完整命令。"""
        validate(self.specs, self.parts)

    def test_static_only(self):
        """中文：压缩只替换规格，两个设备的身份、房间和动态状态完全一致。"""
        import json
        for case in self.parts['test']:
            full = json.loads(render(case, self.specs, 'full').split('\n设备：')[1])
            short = json.loads(render(case, self.specs, 'compressed').split('\n设备：')[1])
            for a, b in zip(full, short):
                a.pop('spec')
                self.assertIn(b.pop('spec'), [s['token'] for s in self.specs])
                self.assertEqual(a, b)

    def test_no_implicit_spec(self):
        """中文：压缩输入没有范围、答案或规格字典，允许模型仅从学到的token获取规格。"""
        for case in self.parts['test']:
            text = render(case, self.specs)
            self.assertNotIn('expected', text)
            self.assertNotIn('min', text)
            self.assertNotIn('max', text)
            self.assertNotIn('spec_id', text)

    def test_same_family_requires_spec(self):
        """中文：同名同类设备最大值随规格改变，不能靠名称总猜同一范围。"""
        for family in {s['family'] for s in self.specs}:
            rows = [c for c in self.parts['test'] if c['family']==family and c['intent']=='max']
            self.assertEqual(len({c['expected']['value'] for c in rows}), 2)

    def test_counterfactual(self):
        """中文：仅交换同类规格即可改变部分标准答案，证明确实需要规格身份。"""
        lookup = {s['id']: s for s in self.specs}
        changed_count = 0
        for case in self.parts['test']:
            changed = deepcopy(case)
            for device in changed['devices']:
                current = lookup[device['spec_id']]
                device['spec_id'] = next(s['id'] for s in self.specs if s['family']==current['family'] and s['id']!=current['id'])
            changed_count += answer(changed, self.specs) != case['expected']
        self.assertGreater(changed_count, 64)

    def test_state_cannot_reveal_range(self):
        """中文：当前数值在同类两种范围交集内，不能作为规格身份的旁路线索。"""
        for rows in self.parts.values():
            for case in rows:
                pair = [s for s in self.specs if s['family']==case['family']]
                for device in case['devices']:
                    value = device['state'][pair[0]['action']]
                    self.assertTrue(all(s['low'] <= value <= s['high'] for s in pair))


if __name__ == '__main__':
    unittest.main(verbosity=2)
