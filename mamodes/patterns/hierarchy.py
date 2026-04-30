"""
层级管控模式实现
"""
from typing import Any, Dict, List

from .base import BasePattern
from ..models import (
    ExecutionEvent,
    IOContract,
    MessageField,
    MessageType,
    RetryPolicy,
    FallbackPath,
    TaskNode,
    message_type_to_dict,
)


class HierarchyPattern(BasePattern):
    """层级管控模式
    
    适用场景：需要层级式决策、任务逐级分配、问题升级处理的场景
    特点：严格的汇报关系、逐级决策、升级机制
    """
    
    mode = "hierarchy"
    applicable_scenarios = [
        {
            "name": "大型项目管理",
            "description": "CEO->部门经理->项目经理->执行层的层级式任务管理",
            "key_characteristics": "逐级决策、进度汇报、问题升级"
        },
        {
            "name": "客服工单处理",
            "description": "一线客服->二线技术支持->三线专家的层级式工单处理",
            "key_characteristics": "按复杂度升级、逐级处理、SLA约束"
        },
        {
            "name": "审批工作流",
            "description": "申请人->直属经理->总监->CEO的层级式审批流程",
            "key_characteristics": "逐级审批、权限控制、超时升级"
        }
    ]
    
    def get_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """构建层级管控模式的任务树"""
        scenario_name = scenario.get("name", "")
        
        if scenario_name == "project_management":
            return self._build_project_management_task_tree(scenario)
        elif scenario_name == "customer_support":
            return self._build_customer_support_task_tree(scenario)
        else:
            return self._build_generic_task_tree(scenario)
    
    def _build_project_management_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """项目管理层级任务树"""
        executive_tasks = [
            TaskNode(
                id="dev_task_1",
                name="模块A开发",
                description="核心功能模块A的开发实现",
                agent_role="developer",
                dependencies=[],
                io_contract=IOContract(
                    inputs={"spec": "模块设计规格", "tech_stack": "技术栈要求"},
                    outputs={"code": "源代码", "test": "单元测试", "doc": "技术文档"}
                )
            ),
            TaskNode(
                id="dev_task_2",
                name="模块B开发",
                description="核心功能模块B的开发实现",
                agent_role="developer",
                dependencies=[],
                io_contract=IOContract(
                    inputs={"spec": "模块设计规格", "tech_stack": "技术栈要求"},
                    outputs={"code": "源代码", "test": "单元测试", "doc": "技术文档"}
                )
            )
        ]
        
        pm_level = TaskNode(
            id="pm_execution",
            name="项目执行层",
            description="项目经理管理开发团队执行具体任务",
            agent_role="project_manager",
            dependencies=[],
            io_contract=IOContract(
                inputs={"project_plan": "项目计划", "resource_alloc": "资源分配"},
                outputs={"delivery": "交付物", "status_report": "状态报告"}
            ),
            sub_tasks=executive_tasks
        )
        
        manager_level = TaskNode(
            id="dept_management",
            name="部门管理层",
            description="部门经理监督多个项目经理",
            agent_role="department_manager",
            dependencies=[],
            io_contract=IOContract(
                inputs={"department_goals": "部门目标", "budget": "部门预算"},
                outputs={"quarterly_report": "季度报告", "resource_adjust": "资源调整建议"}
            ),
            sub_tasks=[pm_level]
        )
        
        ceo_level = TaskNode(
            id="executive_decision",
            name="高管决策层",
            description="CEO制定战略方向和重大决策",
            agent_role="ceo",
            dependencies=[],
            io_contract=IOContract(
                inputs={"market_analysis": "市场分析", "company_strategy": "公司战略"},
                outputs={"strategic_decision": "战略决策", "resource_allocation": "全局资源分配"}
            ),
            sub_tasks=[manager_level]
        )
        
        root = TaskNode(
            id="org_hierarchy",
            name="组织层级结构",
            description="从高管到执行层的完整层级",
            agent_role="system",
            dependencies=[],
            io_contract=IOContract(
                inputs={"business_goal": "业务目标"},
                outputs={"project_deliverable": "项目交付物"}
            ),
            sub_tasks=[ceo_level]
        )
        
        return root
    
    def _build_customer_support_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """客服工单层级任务树"""
        level3_task = TaskNode(
            id="expert_resolution",
            name="专家级问题解决",
            description="处理复杂的系统级问题和设计缺陷",
            agent_role="expert_support",
            dependencies=[],
            io_contract=IOContract(
                inputs={"escalated_issue": "升级问题", "root_cause": "根本原因分析"},
                outputs={"permanent_fix": "永久修复", "knowledge_update": "知识库更新"}
            )
        )
        
        level2_task = TaskNode(
            id="tech_support",
            name="技术支持层",
            description="处理技术问题，无法解决时升级到专家",
            agent_role="tech_support",
            dependencies=[],
            io_contract=IOContract(
                inputs={"escalated_ticket": "升级工单", "tech_spec": "技术规格"},
                outputs={"resolution": "解决方案", "escalation": "升级请求"}
            ),
            sub_tasks=[level3_task]
        )
        
        level1_task = TaskNode(
            id="frontline_support",
            name="一线客服层",
            description="处理常见问题，无法解决时升级",
            agent_role="frontline_agent",
            dependencies=[],
            io_contract=IOContract(
                inputs={"customer_query": "客户问题", "kb_access": "知识库访问"},
                outputs={"resolution": "解决方案", "escalation": "升级请求"}
            ),
            sub_tasks=[level2_task]
        )
        
        root = TaskNode(
            id="support_hierarchy",
            name="客服层级结构",
            description="从一线客服到专家支持的三层结构",
            agent_role="support_system",
            dependencies=[],
            io_contract=IOContract(
                inputs={"customer_ticket": "客户工单"},
                outputs={"ticket_resolution": "工单解决结果"}
            ),
            sub_tasks=[level1_task]
        )
        
        return root
    
    def _build_generic_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """通用层级任务树"""
        executor_task = TaskNode(
            id="executor_task",
            name="执行层任务",
            description="最底层的执行任务",
            agent_role="executor",
            dependencies=[],
            io_contract=IOContract(
                inputs={"task_detail": "任务详情"},
                outputs={"task_result": "任务结果", "escalation": "升级请求"}
            )
        )
        
        middle_task = TaskNode(
            id="middle_task",
            name="中间层任务",
            description="中间管理层任务",
            agent_role="middle_manager",
            dependencies=[],
            io_contract=IOContract(
                inputs={"delegated_task": "委派任务", "executor_result": "执行层结果"},
                outputs={"aggregated_result": "汇总结果", "escalation": "升级请求"}
            ),
            sub_tasks=[executor_task]
        )
        
        top_task = TaskNode(
            id="top_task",
            name="决策层任务",
            description="最高层决策任务",
            agent_role="decision_maker",
            dependencies=[],
            io_contract=IOContract(
                inputs={"strategic_goal": "战略目标", "middle_result": "中间层结果"},
                outputs={"final_decision": "最终决策"}
            ),
            sub_tasks=[middle_task]
        )
        
        root = TaskNode(
            id="hierarchy_root",
            name=scenario.get("name", "层级任务"),
            description=scenario.get("description", "层级管控任务"),
            agent_role="system",
            dependencies=[],
            io_contract=IOContract(
                inputs={"input": "任务输入"},
                outputs={"output": "任务输出"}
            ),
            sub_tasks=[top_task]
        )
        
        return root
    
    def get_communication_protocol(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """获取层级管控通信协议"""
        message_types = [
            MessageType(
                name="TaskDelegation",
                purpose="上级向下级委派任务",
                fields=[
                    MessageField("task_id", "string", True, "任务唯一标识"),
                    MessageField("task_description", "string", True, "任务描述"),
                    MessageField("priority", "string", True, "优先级: high/medium/low"),
                    MessageField("deadline", "string", False, "截止时间"),
                    MessageField("escalation_threshold", "string", False, "升级阈值条件")
                ],
                sender_roles=["ceo", "department_manager", "project_manager", "tech_support", "frontline_agent"],
                receiver_roles=["department_manager", "project_manager", "developer", "tech_support", "expert_support"]
            ),
            MessageType(
                name="StatusReport",
                purpose="下级向上级汇报任务状态",
                fields=[
                    MessageField("task_id", "string", True, "任务唯一标识"),
                    MessageField("status", "string", True, "状态: pending/in_progress/completed/blocked"),
                    MessageField("progress_percent", "number", False, "完成百分比"),
                    MessageField("next_report_time", "string", False, "下次汇报时间")
                ],
                sender_roles=["developer", "tech_support", "expert_support", "frontline_agent", "project_manager"],
                receiver_roles=["project_manager", "tech_support", "department_manager", "ceo"]
            ),
            MessageType(
                name="EscalationRequest",
                purpose="下级向上级请求升级处理复杂问题",
                fields=[
                    MessageField("ticket_id", "string", True, "工单/任务标识"),
                    MessageField("reason", "string", True, "升级原因"),
                    MessageField("attempts_made", "number", True, "已尝试次数"),
                    MessageField("urgency", "string", True, "紧急程度: critical/high/medium"),
                    MessageField("current_status", "string", False, "当前状态描述")
                ],
                sender_roles=["developer", "tech_support", "frontline_agent", "project_manager"],
                receiver_roles=["tech_support", "expert_support", "department_manager", "ceo"]
            ),
            MessageType(
                name="EscalationAck",
                purpose="上级确认收到升级请求",
                fields=[
                    MessageField("ticket_id", "string", True, "工单/任务标识"),
                    MessageField("assigned_to", "string", True, "分配给"),
                    MessageField("expected_response_time", "string", False, "预计响应时间"),
                    MessageField("additional_info_needed", "array", False, "需要的附加信息")
                ],
                sender_roles=["tech_support", "expert_support", "department_manager", "ceo"],
                receiver_roles=["developer", "tech_support", "frontline_agent", "project_manager"]
            ),
            MessageType(
                name="DecisionRequest",
                purpose="请求上级做出决策",
                fields=[
                    MessageField("decision_id", "string", True, "决策标识"),
                    MessageField("context", "string", True, "决策背景"),
                    MessageField("options", "array", True, "可选方案列表"),
                    MessageField("recommendation", "string", False, "推荐方案"),
                    MessageField("deadline", "string", False, "决策截止时间")
                ],
                sender_roles=["project_manager", "department_manager"],
                receiver_roles=["department_manager", "ceo"]
            ),
            MessageType(
                name="DecisionResponse",
                purpose="上级回复决策结果",
                fields=[
                    MessageField("decision_id", "string", True, "决策标识"),
                    MessageField("decision", "string", True, "决策内容"),
                    MessageField("rationale", "string", False, "决策理由"),
                    MessageField("action_items", "array", False, "后续行动项")
                ],
                sender_roles=["department_manager", "ceo"],
                receiver_roles=["project_manager", "department_manager"]
            )
        ]
        
        sequence_diagram = [
            {"step": "1", "from": "ceo", "to": "department_manager", "message": "TaskDelegation", "description": "委派部门目标"},
            {"step": "2", "from": "department_manager", "to": "project_manager", "message": "TaskDelegation", "description": "委派项目任务"},
            {"step": "3", "from": "project_manager", "to": "developer", "message": "TaskDelegation", "description": "委派开发任务"},
            {"step": "4", "from": "developer", "to": "project_manager", "message": "StatusReport", "description": "汇报开发进度"},
            {"step": "5", "from": "developer", "to": "project_manager", "message": "EscalationRequest", "description": "遇到阻塞请求升级"},
            {"step": "6", "from": "project_manager", "to": "developer", "message": "EscalationAck", "description": "确认升级请求"},
            {"step": "7", "from": "project_manager", "to": "department_manager", "message": "DecisionRequest", "description": "请求决策"},
            {"step": "8", "from": "department_manager", "to": "project_manager", "message": "DecisionResponse", "description": "回复决策"},
            {"step": "9", "from": "developer", "to": "project_manager", "message": "StatusReport", "description": "任务完成汇报"},
            {"step": "10", "from": "project_manager", "to": "department_manager", "message": "StatusReport", "description": "项目完成汇总"},
            {"step": "11", "from": "department_manager", "to": "ceo", "message": "StatusReport", "description": "部门目标完成汇报"}
        ]
        
        retry_policy = RetryPolicy(
            max_attempts=2,
            backoff_strategy="linear",
            retry_on_errors=["timeout_error", "communication_failure"]
        )
        
        fallback_paths = [
            FallbackPath(
                trigger_condition="下级在规定时间内未回复",
                fallback_action="自动发送提醒，仍无响应则升级到更上一级",
                responsible_agent="上级角色"
            ),
            FallbackPath(
                trigger_condition="升级请求在SLA时间内未处理",
                fallback_action="自动升级到更高层级，并通知相关负责人",
                responsible_agent="系统监督者"
            ),
            FallbackPath(
                trigger_condition="决策请求超时",
                fallback_action="使用默认决策或标记为待人工干预",
                responsible_agent="请求者或系统"
            )
        ]
        
        return {
            "message_types": [message_type_to_dict(mt) for mt in message_types],
            "sequence_diagram": sequence_diagram,
            "retry_policy": {
                "max_attempts": retry_policy.max_attempts,
                "backoff_strategy": retry_policy.backoff_strategy,
                "retry_on_errors": retry_policy.retry_on_errors
            },
            "fallback_paths": [
                {
                    "trigger_condition": fp.trigger_condition,
                    "fallback_action": fp.fallback_action,
                    "responsible_agent": fp.responsible_agent
                }
                for fp in fallback_paths
            ]
        }
    
    def simulate_execution(self, scenario: Dict[str, Any]) -> List[ExecutionEvent]:
        """模拟执行 - 体现层级管控流程"""
        scenario_name = scenario.get("name", "")
        events = []
        timestamp = 1
        
        if scenario_name == "project_management":
            events.extend(self._simulate_project_management(scenario, timestamp))
        elif scenario_name == "customer_support":
            events.extend(self._simulate_customer_support(scenario, timestamp))
        else:
            events.extend(self._simulate_generic(scenario, timestamp))
        
        return events
    
    def _simulate_project_management(self, scenario: Dict[str, Any], start_ts: int) -> List[ExecutionEvent]:
        """模拟项目管理场景"""
        ts = start_ts
        events = []
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_DELEGATION",
            sender="ceo",
            receiver="department_manager",
            message="委派Q3电商平台开发项目，目标：3个月内上线",
            metadata={"task_id": "proj_q3_ecommerce", "priority": "high", "deadline": "Q3结束"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_DELEGATION",
            sender="department_manager",
            receiver="project_manager",
            message="分解电商项目为前端、后端、测试三个子项目",
            metadata={"task_id": "proj_frontend_backend_test", "parent_task": "proj_q3_ecommerce"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_DELEGATION",
            sender="project_manager",
            receiver="developer",
            message="分配用户模块开发任务，含登录、注册、个人中心",
            metadata={"task_id": "task_user_module", "priority": "medium", "deadline": "2周后"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="developer",
            receiver="project_manager",
            message="用户模块开发进度: 30% - 登录功能已完成",
            metadata={"task_id": "task_user_module", "status": "in_progress", "progress_percent": 30}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="ESCALATION_REQUEST",
            sender="developer",
            receiver="project_manager",
            message="遇到技术阻塞：第三方认证API接口不稳定，已尝试2次仍失败",
            metadata={
                "ticket_id": "task_user_module",
                "reason": "第三方API不稳定",
                "attempts_made": 2,
                "urgency": "high"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="ESCALATION_ACK",
            sender="project_manager",
            receiver="developer",
            message="已收到升级请求，分配技术专家协助，预计1小时内响应",
            metadata={
                "ticket_id": "task_user_module",
                "assigned_to": "tech_specialist",
                "expected_response_time": "1小时"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="DECISION_REQUEST",
            sender="project_manager",
            receiver="department_manager",
            message="请求决策：是否更换第三方认证提供商？选项：A继续调试 B更换提供商",
            metadata={
                "decision_id": "dec_001",
                "options": ["A: 继续调试当前提供商", "B: 更换备用提供商"],
                "recommendation": "B",
                "deadline": "24小时内"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="DECISION_RESPONSE",
            sender="department_manager",
            receiver="project_manager",
            message="决策：选择方案B - 更换备用提供商。理由：时间紧迫，项目进度优先。",
            metadata={
                "decision_id": "dec_001",
                "decision": "B",
                "rationale": "时间紧迫，项目进度优先，备用提供商SLA更可靠"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="developer",
            receiver="project_manager",
            message="用户模块开发完成: 100% - 所有功能已实现并通过单元测试",
            metadata={"task_id": "task_user_module", "status": "completed", "progress_percent": 100}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="project_manager",
            receiver="department_manager",
            message="项目进度汇总: 80% - 核心模块已完成，剩余测试和优化",
            metadata={"parent_task": "proj_q3_ecommerce", "status": "in_progress", "progress_percent": 80}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="department_manager",
            receiver="ceo",
            message="Q3电商项目进度汇报: 85%完成，预计提前2天交付",
            metadata={"task_id": "proj_q3_ecommerce", "status": "in_progress", "progress_percent": 85}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="WORKFLOW_COMPLETE",
            sender="ceo",
            receiver="system",
            message="Q3电商项目层级管控流程完成，项目顺利交付",
            metadata={
                "hierarchy_levels": 4,
                "escalations_handled": 1,
                "decisions_made": 1,
                "final_status": "success"
            }
        ))
        
        return events
    
    def _simulate_customer_support(self, scenario: Dict[str, Any], start_ts: int) -> List[ExecutionEvent]:
        """模拟客服工单场景"""
        ts = start_ts
        events = []
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_DELEGATION",
            sender="system",
            receiver="frontline_agent",
            message="新工单分配: 客户反馈无法登录账户",
            metadata={"ticket_id": "TKT-2024-001", "priority": "medium", "sla": "4小时"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="frontline_agent",
            receiver="system",
            message="正在检查客户账户状态，初步诊断可能是密码问题",
            metadata={"ticket_id": "TKT-2024-001", "status": "in_progress"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="ESCALATION_REQUEST",
            sender="frontline_agent",
            receiver="tech_support",
            message="问题升级：重置密码后客户仍无法登录，怀疑是底层认证服务问题",
            metadata={
                "ticket_id": "TKT-2024-001",
                "reason": "认证服务异常",
                "attempts_made": 2,
                "urgency": "high"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="ESCALATION_ACK",
            sender="tech_support",
            receiver="frontline_agent",
            message="已接收升级工单，正在检查认证服务日志",
            metadata={"ticket_id": "TKT-2024-001", "assigned_to": "tech_support_01"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="tech_support",
            receiver="frontline_agent",
            message="发现认证服务连接池耗尽，正在临时扩容",
            metadata={"ticket_id": "TKT-2024-001", "status": "in_progress"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="ESCALATION_REQUEST",
            sender="tech_support",
            receiver="expert_support",
            message="二次升级：连接池问题是表象，根本原因是数据库查询死锁，需要DBA介入",
            metadata={
                "ticket_id": "TKT-2024-001",
                "reason": "数据库死锁",
                "attempts_made": 3,
                "urgency": "critical"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="ESCALATION_ACK",
            sender="expert_support",
            receiver="tech_support",
            message="专家已介入，正在分析数据库死锁日志",
            metadata={"ticket_id": "TKT-2024-001", "assigned_to": "dba_expert"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="expert_support",
            receiver="tech_support",
            message="已定位死锁根源，正在执行紧急修复，预计15分钟完成",
            metadata={"ticket_id": "TKT-2024-001", "status": "in_progress"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="expert_support",
            receiver="tech_support",
            message="数据库死锁已修复，认证服务恢复正常",
            metadata={"ticket_id": "TKT-2024-001", "status": "resolved"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="tech_support",
            receiver="frontline_agent",
            message="问题已彻底解决，客户可以正常登录",
            metadata={"ticket_id": "TKT-2024-001", "status": "resolved"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="frontline_agent",
            receiver="system",
            message="工单已关闭: 通知客户问题解决，满意度调查已发送",
            metadata={"ticket_id": "TKT-2024-001", "status": "closed", "resolution_time": "2小时30分"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="WORKFLOW_COMPLETE",
            sender="system",
            receiver="system",
            message="客服工单层级处理流程完成",
            metadata={
                "escalation_levels": 2,
                "total_handlers": 3,
                "resolution_time": "2小时30分",
                "within_sla": True,
                "final_status": "success"
            }
        ))
        
        return events
    
    def _simulate_generic(self, scenario: Dict[str, Any], start_ts: int) -> List[ExecutionEvent]:
        """通用层级模拟"""
        ts = start_ts
        events = []
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_DELEGATION",
            sender="top_level",
            receiver="middle_level",
            message="委派任务",
            metadata={"task_id": "task_001"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_DELEGATION",
            sender="middle_level",
            receiver="executor",
            message="委派具体执行任务",
            metadata={"task_id": "task_001_sub"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="executor",
            receiver="middle_level",
            message="执行中，进度50%",
            metadata={"task_id": "task_001_sub", "progress_percent": 50}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="ESCALATION_REQUEST",
            sender="executor",
            receiver="middle_level",
            message="遇到问题需要升级",
            metadata={"ticket_id": "task_001_sub", "attempts_made": 1}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="DECISION_REQUEST",
            sender="middle_level",
            receiver="top_level",
            message="请求决策",
            metadata={"decision_id": "dec_001"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="DECISION_RESPONSE",
            sender="top_level",
            receiver="middle_level",
            message="决策：继续执行",
            metadata={"decision_id": "dec_001"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="executor",
            receiver="middle_level",
            message="任务完成",
            metadata={"task_id": "task_001_sub", "status": "completed"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="STATUS_REPORT",
            sender="middle_level",
            receiver="top_level",
            message="任务汇总完成",
            metadata={"task_id": "task_001", "status": "completed"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="WORKFLOW_COMPLETE",
            sender="top_level",
            receiver="system",
            message="层级任务完成",
            metadata={"escalations": 1, "decisions": 1, "final_status": "success"}
        ))
        
        return events
    
    def _get_task_tree_description(self) -> str:
        return """层级管控模式的任务树特点：
- 根节点：最高层决策者(CEO/总监)
- 中间节点：各级管理者(部门经理/项目经理)
- 叶节点：实际执行者(开发人员/一线客服)
- 严格层级：任务只能在相邻层级间传递
- 升级机制：问题无法解决时只能向上一级升级
- 逐级决策：决策需要逐层上报"""
    
    def _get_agent_roles(self) -> List[Dict[str, str]]:
        return [
            {"role": "ceo", "description": "首席执行官，战略决策层"},
            {"role": "department_manager", "description": "部门经理，战术管理层"},
            {"role": "project_manager", "description": "项目经理，执行管理层"},
            {"role": "developer", "description": "开发人员，任务执行者"},
            {"role": "frontline_agent", "description": "一线客服，初步问题处理"},
            {"role": "tech_support", "description": "技术支持，二线技术问题处理"},
            {"role": "expert_support", "description": "专家支持，三线复杂问题解决"},
            {"role": "system", "description": "系统协调者"}
        ]
    
    def _generate_summary(self, scenario: Dict[str, Any], events: List[ExecutionEvent]) -> str:
        scenario_name = scenario.get("name", "unknown")
        
        escalations = sum(1 for e in events if e.event_type == "ESCALATION_REQUEST")
        decisions = sum(1 for e in events if e.event_type == "DECISION_RESPONSE")
        delegations = sum(1 for e in events if e.event_type == "TASK_DELEGATION")
        
        return f"""【层级管控模式执行摘要】

场景名称: {scenario_name}
场景描述: {scenario.get('description', 'N/A')}

执行统计:
- 总事件数: {len(events)}
- 任务委派数: {delegations}
- 升级请求数: {escalations}
- 决策次数: {decisions}

层级特点:
- 严格的汇报关系
- 逐级任务分配
- 问题升级机制
- 层级式决策

适用场景建议:
- 需要严格权限控制的审批流程
- 需要逐级处理的客服工单
- 大型组织的项目管理
- 有明确SLA要求的服务流程"""
