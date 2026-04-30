"""
命令行界面模块
"""
import argparse
import json
import os
import sys
from typing import Any, Dict, Optional

from .patterns.cooperation import CooperationPattern
from .patterns.hierarchy import HierarchyPattern
from .patterns.competition import CompetitionPattern
from .scenarios import get_builtin_scenario, validate_scenario, BUILTIN_SCENARIOS
from .reporter import ReportGenerator


VALID_MODES = ["cooperation", "hierarchy", "competition"]


class CLIError(Exception):
    """CLI错误异常"""
    exit_code: int
    
    def __init__(self, message: str, exit_code: int = 1):
        super().__init__(message)
        self.exit_code = exit_code


def get_pattern(mode: str):
    """获取模式实例"""
    if mode == "cooperation":
        return CooperationPattern()
    elif mode == "hierarchy":
        return HierarchyPattern()
    elif mode == "competition":
        return CompetitionPattern()
    else:
        raise CLIError(f"无效的模式: '{mode}'。有效模式: {', '.join(VALID_MODES)}", exit_code=2)


def parse_scenario_file(file_path: str) -> Dict[str, Any]:
    """解析场景文件"""
    if not os.path.exists(file_path):
        raise CLIError(f"场景文件不存在: '{file_path}'", exit_code=3)
    
    if not os.path.isfile(file_path):
        raise CLIError(f"路径不是文件: '{file_path}'", exit_code=3)
    
    ext = os.path.splitext(file_path)[1].lower()
    
    try:
        if ext == ".json":
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                try:
                    data = json.loads(content)
                except json.JSONDecodeError:
                    data = {
                        "name": os.path.basename(file_path),
                        "description": content[:500] if len(content) > 500 else content,
                        "mode": "cooperation",
                        "business_context": content,
                        "goals": ["完成分析"],
                        "constraints": []
                    }
        
        validation = validate_scenario(data)
        if not validation["valid"]:
            missing = validation["missing_fields"]
            raise CLIError(f"场景数据缺少必需字段: {', '.join(missing)}", exit_code=4)
        
        return data
        
    except json.JSONDecodeError as e:
        raise CLIError(f"JSON解析错误: {str(e)}", exit_code=4)
    except IOError as e:
        raise CLIError(f"文件读取错误: {str(e)}", exit_code=5)


def load_scenario(mode: str, scenario_name: Optional[str] = None, 
                  scenario_file: Optional[str] = None) -> Dict[str, Any]:
    """加载场景"""
    if scenario_file:
        scenario = parse_scenario_file(scenario_file)
        scenario_mode = scenario.get("mode")
        if scenario_mode and scenario_mode != mode:
            print(f"警告: 场景文件中的模式 '{scenario_mode}' 与命令行指定的模式 '{mode}' 不一致，使用命令行指定的模式", 
                  file=sys.stderr)
            scenario["mode"] = mode
        return scenario
    
    if scenario_name:
        try:
            return get_builtin_scenario(mode, scenario_name)
        except ValueError as e:
            raise CLIError(str(e), exit_code=6)
    
    builtin_scenarios = BUILTIN_SCENARIOS.get(mode, {})
    if builtin_scenarios:
        first_scenario = next(iter(builtin_scenarios.values()))
        print(f"警告: 未指定场景，使用默认场景: {first_scenario.get('name')}", file=sys.stderr)
        return first_scenario
    
    raise CLIError("未指定场景且无可用的默认场景", exit_code=7)


def validate_output_path(output_path: str) -> None:
    """验证输出路径是否可写"""
    if not output_path:
        return
    
    dir_name = os.path.dirname(output_path)
    if dir_name and not os.path.exists(dir_name):
        try:
            os.makedirs(dir_name, exist_ok=True)
        except OSError as e:
            raise CLIError(f"无法创建输出目录 '{dir_name}': {str(e)}", exit_code=8)
    
    if os.path.exists(output_path):
        if not os.path.isfile(output_path):
            raise CLIError(f"输出路径 '{output_path}' 不是文件", exit_code=8)
        if not os.access(output_path, os.W_OK):
            raise CLIError(f"输出文件 '{output_path}' 不可写", exit_code=8)
    else:
        if dir_name:
            if not os.access(dir_name, os.W_OK):
                raise CLIError(f"输出目录 '{dir_name}' 不可写", exit_code=8)
        else:
            if not os.access(".", os.W_OK):
                raise CLIError(f"当前目录不可写", exit_code=8)


def run_mode(mode: str, scenario_name: Optional[str] = None, 
             scenario_file: Optional[str] = None, 
             output_path: Optional[str] = None) -> int:
    """运行指定模式"""
    try:
        pattern = get_pattern(mode)
        scenario = load_scenario(mode, scenario_name, scenario_file)
        
        if output_path:
            validate_output_path(output_path)
        
        result_dict = pattern.to_result_dict(scenario)
        
        report = ReportGenerator.generate_report(result_dict)
        
        print(report)
        
        if output_path:
            ReportGenerator.export_json(result_dict, output_path)
            print(f"\nJSON已导出到: {output_path}", file=sys.stderr)
        
        return 0
        
    except CLIError as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        return e.exit_code
    except Exception as e:
        print(f"意外错误: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 99


def list_scenarios(mode: Optional[str] = None) -> int:
    """列出内置场景"""
    print("可用的内置场景:")
    print("-" * 50)
    
    if mode:
        if mode not in VALID_MODES:
            print(f"错误: 无效的模式 '{mode}'", file=sys.stderr)
            return 2
        
        scenarios = BUILTIN_SCENARIOS.get(mode, {})
        mode_display = {
            "cooperation": "分工协作模式",
            "hierarchy": "层级管控模式",
            "competition": "竞争博弈模式"
        }.get(mode, mode)
        
        print(f"\n[{mode_display}]")
        for name, data in scenarios.items():
            print(f"  - {name}: {data.get('description', 'N/A')}")
    else:
        for m in VALID_MODES:
            scenarios = BUILTIN_SCENARIOS.get(m, {})
            mode_display = {
                "cooperation": "分工协作模式",
                "hierarchy": "层级管控模式",
                "competition": "竞争博弈模式"
            }.get(m, m)
            
            print(f"\n[{mode_display}]")
            for name, data in scenarios.items():
                print(f"  - {name}: {data.get('description', 'N/A')}")
    
    print("\n使用方式: --mode <模式> --scenario <场景名>")
    return 0


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog="mamodes",
        description="多 Agent 协同模式参考实现 - 生成结构化报告和JSON导出",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python -m mamodes --mode cooperation --scenario web_development --out result.json
  python -m mamodes --mode hierarchy --scenario customer_support
  python -m mamodes --mode competition --scenario-file my_scenario.json

可用模式:
  cooperation  - 分工协作模式
  hierarchy    - 层级管控模式
  competition  - 竞争博弈模式
        """
    )
    
    parser.add_argument(
        "--mode", "-m",
        type=str,
        required=True,
        choices=VALID_MODES,
        help="指定协同模式: cooperation | hierarchy | competition"
    )
    
    parser.add_argument(
        "--scenario", "-s",
        type=str,
        help="指定内置场景名称 (使用 --list-scenarios 查看可用场景)"
    )
    
    parser.add_argument(
        "--scenario-file", "-f",
        type=str,
        help="从文件加载场景 (支持JSON或纯文本)"
    )
    
    parser.add_argument(
        "--out", "-o",
        type=str,
        help="指定JSON输出文件路径 (如不指定则仅输出报告到stdout)"
    )
    
    parser.add_argument(
        "--list-scenarios", "-l",
        action="store_true",
        help="列出所有可用的内置场景"
    )
    
    parser.add_argument(
        "--version", "-v",
        action="version",
        version="%(prog)s 1.0.0"
    )
    
    return parser


def main(argv=None) -> int:
    """主函数"""
    parser = create_parser()
    
    args = parser.parse_args(argv)
    
    if args.list_scenarios:
        return list_scenarios(args.mode if "mode" in args else None)
    
    if args.scenario and args.scenario_file:
        print("错误: 不能同时指定 --scenario 和 --scenario-file", file=sys.stderr)
        return 10
    
    return run_mode(
        mode=args.mode,
        scenario_name=args.scenario,
        scenario_file=args.scenario_file,
        output_path=args.out
    )


if __name__ == "__main__":
    sys.exit(main())
