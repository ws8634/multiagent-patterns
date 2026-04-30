"""
核心数据模型定义
"""
import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class ModeType(Enum):
    COOPERATION = "cooperation"
    HIERARCHY = "hierarchy"
    COMPETITION = "competition"


@dataclass
class IOContract:
    inputs: Dict[str, str]
    outputs: Dict[str, str]


@dataclass
class TaskNode:
    id: str
    name: str
    description: str
    agent_role: str
    dependencies: List[str]
    io_contract: IOContract
    sub_tasks: List["TaskNode"] = field(default_factory=list)


@dataclass
class TaskTree:
    root: TaskNode
    dependency_graph: Dict[str, List[str]]
    execution_order: List[str]


@dataclass
class MessageField:
    name: str
    type: str
    required: bool
    description: str


@dataclass
class MessageType:
    name: str
    purpose: str
    fields: List[MessageField]
    sender_roles: List[str]
    receiver_roles: List[str]


@dataclass
class RetryPolicy:
    max_attempts: int
    backoff_strategy: str
    retry_on_errors: List[str]


@dataclass
class FallbackPath:
    trigger_condition: str
    fallback_action: str
    responsible_agent: str


@dataclass
class CommunicationProtocol:
    message_types: List[MessageType]
    sequence_diagram: List[Dict[str, str]]
    retry_policy: RetryPolicy
    fallback_paths: List[FallbackPath]


@dataclass
class ExecutionEvent:
    timestamp: int
    event_type: str
    sender: str
    receiver: str
    message: str
    metadata: Dict[str, Any]


@dataclass
class SimulationResult:
    events: List[ExecutionEvent]
    final_output: str
    agent_interactions: List[Dict[str, Any]]


@dataclass
class Scenario:
    name: str
    description: str
    mode: ModeType
    business_context: str
    goals: List[str]
    constraints: List[str]
    required_fields: List[str] = field(default_factory=lambda: ["name", "description", "mode"])


@dataclass
class PatternResult:
    mode: str
    scenario_name: str
    applicable_scenarios: List[Dict[str, str]]
    task_tree: Dict[str, Any]
    communication_protocol: Dict[str, Any]
    simulation: Dict[str, Any]
    final_summary: str


def task_node_to_dict(node: TaskNode) -> Dict[str, Any]:
    return {
        "id": node.id,
        "name": node.name,
        "description": node.description,
        "agent_role": node.agent_role,
        "dependencies": node.dependencies,
        "io_contract": {
            "inputs": node.io_contract.inputs,
            "outputs": node.io_contract.outputs
        },
        "sub_tasks": [task_node_to_dict(st) for st in node.sub_tasks]
    }


def execution_event_to_dict(event: ExecutionEvent) -> Dict[str, Any]:
    return {
        "timestamp": event.timestamp,
        "event_type": event.event_type,
        "sender": event.sender,
        "receiver": event.receiver,
        "message": event.message,
        "metadata": event.metadata
    }


def message_type_to_dict(msg_type: MessageType) -> Dict[str, Any]:
    return {
        "name": msg_type.name,
        "purpose": msg_type.purpose,
        "fields": [
            {
                "name": f.name,
                "type": f.type,
                "required": f.required,
                "description": f.description
            }
            for f in msg_type.fields
        ],
        "sender_roles": msg_type.sender_roles,
        "receiver_roles": msg_type.receiver_roles
    }
