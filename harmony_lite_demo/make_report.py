"""中文：读取已有M01轨迹刷新MiCU式配图，保留已核验正文、评分与冻结记录。"""
from pathlib import Path
import importlib.util


def main():
    """中文：复用统一配图入口，仅生成第6份的新版本图并更新文档图片引用。"""
    project = Path(__file__).resolve().parents[1]
    source = project / 'finally new paper/1129 adahome复现/assets/5_6_生成架构与实例配图.py'
    spec = importlib.util.spec_from_file_location('harmony_report_figures', source)
    if spec is None or spec.loader is None:
        raise RuntimeError('配图模块不可用')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.generate('6')


if __name__ == '__main__':
    main()
