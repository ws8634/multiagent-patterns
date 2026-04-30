"""
模式基类
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List

from ..models import (
    ExecutionEvent,
    IOContract,
    MessageField,
    MessageType,
    RetryPolicy,
    FallbackPath,
    TaskNode,
    task_node_to_dict,
    execution_event_to_dict,
    message_type_to_dict,
)


class BasePattern(ABC):
    """模式基类"""
    
    mode: str = ""
    applicable_scenarios: List[Dict[str, str]] = []
    
    @abstractmethod
    def get_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """获取任务树"""
        pass
    
    @abstractmethod
    def get_communication_protocol(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """获取通信协议"""
        pass
    
    @abstractmethod
    def simulate_execution(self, scenario: Dict[str, Any]) -> List[ExecutionEvent]:
        """模拟执行"""
        pass
    
    def get_applicable_scenarios(self) -> List[Dict[str, str]]:
        """获取适用场景列表"""
        return self.applicable_scenarios
    
    def to_result_dict(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """转换为结果字典"""
        task_tree = self.get_task_tree(scenario)
        comm_protocol = self.get_communication_protocol(scenario)
        events = self.simulate_execution(scenario)
        
        final_summary = self._generate_summary(scenario, events)
        
        return {
            "mode": self.mode,
            "scenario_name": scenario.get("name", "unknown"),
            "applicable_scenarios": self.applicable_scenarios,
            "task_tree": {
                "root": task_node_to_dict(task_tree),
                "description": self._get_task_tree_description()
            },
            "communication_protocol": comm_protocol,
            "simulation": {
                "events": [execution_event_to_dict(e) for e in events],
                "agent_roles": self._get_agent_roles(),
                "total_steps": len(events)
            },
            "final_summary": final_summary
        }
    
    @abstractmethod
    def _get_task_tree_description(self) -> str:
        """获取任务树描述"""
        pass
    
    @abstractmethod
    def _get_agent_roles(self) -> List[Dict[str, str]]:
        """获取角色列表"""
        pass
    
    @abstractmethod
    def _generate_summary(self, scenario: Dict[str, Any], events: List[ExecutionEvent]) -> str:
        """生成摘要"""
        pass
