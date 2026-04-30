"""
报告生成器模块
"""
import json
from typing import Any, Dict, List


class ReportGenerator:
    """报告生成器"""
    
    MODE_NAMES = {
        "cooperation": "分工协作模式",
        "hierarchy": "层级管控模式",
        "competition": "竞争博弈模式"
    }
    
    @classmethod
    def generate_report(cls, result_dict: Dict[str, Any]) -> str:
        """生成人类可读的报告"""
        mode = result_dict.get("mode", "unknown")
        scenario_name = result_dict.get("scenario_name", "unknown")
        mode_display = cls.MODE_NAMES.get(mode, mode)
        
        lines = []
        lines.append("=" * 70)
        lines.append(f"多 Agent 协同模式分析报告 - {mode_display}")
        lines.append("=" * 70)
        lines.append("")
        
        lines.append("【一、适用场景】")
        lines.append("-" * 40)
        applicable = result_dict.get("applicable_scenarios", [])
        for i, s in enumerate(applicable, 1):
            lines.append(f"  {i}. {s.get('name', 'N/A')}")
            lines.append(f"     描述: {s.get('description', 'N/A')}")
            lines.append(f"     特点: {s.get('key_characteristics', 'N/A')}")
            lines.append("")
        
        lines.append("【二、任务拆分方案】")
        lines.append("-" * 40)
        task_tree = result_dict.get("task_tree", {})
        lines.append(f"  描述: {task_tree.get('description', 'N/A')}")
        lines.append("")
        lines.append("  任务树结构:")
        root = task_tree.get("root", {})
        cls._print_task_tree(root, lines, "    ")
        lines.append("")
        
        lines.append("  子任务依赖与执行顺序:")
        deps = cls._extract_dependencies(root)
        for task_id, dep_list in deps.items():
            if dep_list:
                lines.append(f"    {task_id} 依赖于: {', '.join(dep_list)}")
            else:
                lines.append(f"    {task_id}: 无依赖 (可并行执行)")
        lines.append("")
        
        lines.append("  输入输出契约示例:")
        root_contract = root.get("io_contract", {})
        lines.append(f"    根任务输入: {list(root_contract.get('inputs', {}).keys())}")
        lines.append(f"    根任务输出: {list(root_contract.get('outputs', {}).keys())}")
        lines.append("")
        
        lines.append("【三、通信方案】")
        lines.append("-" * 40)
        comm = result_dict.get("communication_protocol", {})
        
        lines.append("  消息类型定义:")
        msg_types = comm.get("message_types", [])
        for msg in msg_types:
            lines.append(f"    - {msg.get('name', 'N/A')}: {msg.get('purpose', 'N/A')}")
            fields = msg.get("fields", [])
            if fields:
                lines.append(f"      字段:")
                for f in fields:
                    req = "必填" if f.get("required", False) else "可选"
                    lines.append(f"        - {f.get('name', 'N/A')} ({f.get('type', 'N/A')}) - {req}: {f.get('description', 'N/A')}")
        lines.append("")
        
        lines.append("  时序流程:")
        sequence = comm.get("sequence_diagram", [])
        for step in sequence:
            lines.append(f"    {step.get('step', '?')}. {step.get('from', '?')} -> {step.get('to', '?')}: [{step.get('message', '?')}] {step.get('description', '')}")
        lines.append("")
        
        lines.append("  重试策略:")
        retry = comm.get("retry_policy", {})
        lines.append(f"    最大重试次数: {retry.get('max_attempts', 'N/A')}")
        lines.append(f"    退避策略: {retry.get('backoff_strategy', 'N/A')}")
        retry_errors = retry.get("retry_on_errors", [])
        if retry_errors:
            lines.append(f"    可重试错误: {', '.join(retry_errors)}")
        lines.append("")
        
        lines.append("  失败与降级路径:")
        fallbacks = comm.get("fallback_paths", [])
        for i, fb in enumerate(fallbacks, 1):
            lines.append(f"    {i}. 触发条件: {fb.get('trigger_condition', 'N/A')}")
            lines.append(f"       降级动作: {fb.get('fallback_action', 'N/A')}")
            lines.append(f"       负责Agent: {fb.get('responsible_agent', 'N/A')}")
        lines.append("")
        
        lines.append("【四、模拟执行日志】")
        lines.append("-" * 40)
        simulation = result_dict.get("simulation", {})
        events = simulation.get("events", [])
        lines.append(f"  总步骤数: {simulation.get('total_steps', len(events))}")
        lines.append("")
        lines.append("  执行事件流:")
        for event in events:
            ts = event.get("timestamp", 0)
            event_type = event.get("event_type", "N/A")
            sender = event.get("sender", "N/A")
            receiver = event.get("receiver", "N/A")
            msg = event.get("message", "N/A")
            lines.append(f"    [{ts:2d}] {event_type:20s} | {sender:20s} -> {receiver:20s} | {msg}")
        lines.append("")
        
        lines.append("  参与角色:")
        roles = simulation.get("agent_roles", [])
        for role in roles:
            lines.append(f"    - {role.get('role', 'N/A')}: {role.get('description', 'N/A')}")
        lines.append("")
        
        lines.append("【五、执行摘要】")
        lines.append("-" * 40)
        lines.append(result_dict.get("final_summary", "N/A"))
        lines.append("")
        
        lines.append("=" * 70)
        lines.append("报告结束")
        lines.append("=" * 70)
        
        return "\n".join(lines)
    
    @classmethod
    def _print_task_tree(cls, node: Dict[str, Any], lines: List[str], indent: str):
        """递归打印任务树"""
        if not node:
            return
        
        node_id = node.get("id", "unknown")
        name = node.get("name", "unknown")
        agent = node.get("agent_role", "unknown")
        deps = node.get("dependencies", [])
        
        dep_str = f" (依赖: {', '.join(deps)})" if deps else ""
        lines.append(f"{indent}├── {node_id}: {name} [Agent: {agent}]{dep_str}")
        
        sub_tasks = node.get("sub_tasks", [])
        for i, st in enumerate(sub_tasks):
            is_last = i == len(sub_tasks) - 1
            sub_indent = indent + ("│   " if not is_last else "    ")
            cls._print_task_tree(st, lines, sub_indent)
    
    @classmethod
    def _extract_dependencies(cls, node: Dict[str, Any]) -> Dict[str, List[str]]:
        """提取所有任务的依赖关系"""
        deps = {}
        
        def traverse(n: Dict[str, Any]):
            if not n:
                return
            node_id = n.get("id")
            if node_id:
                deps[node_id] = n.get("dependencies", [])
            for st in n.get("sub_tasks", []):
                traverse(st)
        
        traverse(node)
        return deps
    
    @classmethod
    def export_json(cls, result_dict: Dict[str, Any], output_path: str) -> None:
        """导出JSON到文件"""
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result_dict, f, ensure_ascii=False, indent=2, default=str)
    
    @classmethod
    def validate_output_consistency(cls, result_dict: Dict[str, Any], report: str) -> bool:
        """验证报告与JSON内容一致性"""
        mode = result_dict.get("mode")
        scenario = result_dict.get("scenario_name")
        
        checks = [
            (mode in report, "模式名称应出现在报告中"),
            (scenario in report, "场景名称应出现在报告中"),
        ]
        
        return all(c[0] for c in checks)
