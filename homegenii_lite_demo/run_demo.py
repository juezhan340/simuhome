"""中文：批量运行完整轻量复现，产出可重放JSON、脚本和中文报告。"""

import argparse
from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from core import Pipeline, write_json, stamp
from fixtures import demo_cases
from model_client import FixtureProvider, ModelProvider


def save_rule(folder, case, spec):
    """中文：导出可审阅脚本与同名中文说明；导出文件不被自动导入执行。"""
    path = folder / ("rule_" + case + ".py")
    path.write_text('"""中文：本次生成的增强TAP脚本，由Demo的AST解释器执行。"""\n\n' + spec["script"] + "\n", encoding="utf-8")
    path.with_suffix(".中文.md").write_text(f"# {spec['name']}\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n"
        f"输入：家庭状态、devices、event及memory。输出：模拟服务调用及状态变化。\n\n"
        f"触发器：`{json.dumps(spec['trigger'], ensure_ascii=False)}`。意图：{spec['intent']}。\n\n"
        "由runtime.py读取对应规则JSON中的script并解释执行。本文件用于审阅，不能直接作为完整HA python_script部署。\n", encoding="utf-8")


def execute(args):
    """中文：显式区分fixture回放与真实LLM生成，并记录批准及后端验证范围。"""
    cases = demo_cases()
    selected = args.case or list(cases)
    provider = FixtureProvider() if args.provider == "fixture" else ModelProvider(args.env_file)
    pipeline = Pipeline(provider)
    folder = Path(args.output) if args.output else Path(__file__).parent / "outputs" / (datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d_%H%M%S") + "_" + args.provider)
    folder.mkdir(parents=True, exist_ok=False)
    summary = {"provider": provider.name, "model": provider.model, "runs": [], "approval": "scripted --approve" if args.approve else "pending"}
    for case in selected:
        result = pipeline.generate(cases[case]["query"], case=case, inject_error=args.inject_error)
        if result["status"] == "pending_review":
            # 中文：批准请求不能绕过行为验收，失败候选始终保持未批准。
            approved = bool(args.approve and result.get("behavior_test", {}).get("passed"))
            result["approval"] = {"approved": approved, "source": "CLI --approve" if approved else "awaiting user / behavior test failed"}
            if approved:
                result["status"] = "approved_demo_rule"
            save_rule(folder, case, result["rule"])
        write_json(folder / (case + ".json"), result, case + "的完整生成与执行记录")
        passed = bool(result.get("behavior_test", {}).get("passed"))
        summary["runs"].append({"case": case, "status": result["status"], "behavior_passed": passed,
                "attempts": len(result["attempts"]), "seconds": result.get("pipeline_seconds"),
                "compression": result.get("compression")})
        print(json.dumps(summary["runs"][-1], ensure_ascii=True), flush=True)
        if args.verify_ha and case == "air" and args.approve and passed:
            from ha_bridge import verify_purifier
            try:
                verification = verify_purifier(result["rule"])
            except Exception as exc:
                # 中文：可选后端不可用时也保存已完成的真实生成与纠错结果。
                verification = {"passed": False, "error": type(exc).__name__ + ": " + str(exc),
                                "scope": "可选HA联动未完成；生成及本地行为验证另行记录"}
            write_json(folder / "ha_verification.json", verification, "生成动作的HA与SimuHome验证")
            summary["ha_verification"] = verification
    summary["passed"] = sum(x["behavior_passed"] for x in summary["runs"])
    summary["total"] = len(summary["runs"])
    write_json(folder / "summary.json", summary, "批量运行结果汇总")
    print("OUTPUT=" + str(folder.resolve()), flush=True)
    return summary


def main():
    """中文：提供单命令运行入口；默认离线模式明确标记为fixture。"""
    parser = argparse.ArgumentParser(description="HomeGenii轻量复现：fixture不是LLM")
    parser.add_argument("--provider", choices=["fixture", "llm"], default="fixture")
    parser.add_argument("--case", action="append", choices=list(demo_cases()))
    parser.add_argument("--env-file")
    parser.add_argument("--output")
    parser.add_argument("--approve", action="store_true")
    parser.add_argument("--inject-error", action="store_true", help="向第一版脚本注入错误服务名，单独验证纠错闭环")
    parser.add_argument("--verify-ha", action="store_true", help="仅对air验证已有SimuHome净化器动作并恢复")
    args = parser.parse_args()
    result = execute(args)
    raise SystemExit(0 if result["passed"] == result["total"] and result.get("ha_verification", {}).get("passed", True) else 1)


if __name__ == "__main__":
    main()
