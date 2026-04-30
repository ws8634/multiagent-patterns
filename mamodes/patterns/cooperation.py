"""
分工协作模式实现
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


class CooperationPattern(BasePattern):
    """分工协作模式
    
    适用场景：需要多个专业Agent协同完成复杂任务，各Agent有明确的专业领域划分
    """
    
    mode = "cooperation"
    applicable_scenarios = [
        {
            "name": "Web应用开发",
            "description": "前端、后端、数据库、测试等多角色协作开发完整应用",
            "key_characteristics": "角色专业化、任务并行、结果整合"
        },
        {
            "name": "大型文档分析",
            "description": "法律合同、技术文档等复杂文档的多维度分析",
            "key_characteristics": "不同专业视角、信息互补、综合报告"
        },
        {
            "name": "产品设计全流程",
            "description": "产品经理、设计师、工程师协作完成产品设计",
            "key_characteristics": "从需求到落地、多阶段协作、持续迭代"
        }
    ]
    
    def get_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """构建分工协作模式的任务树"""
        scenario_name = scenario.get("name", "")
        
        if scenario_name == "web_development":
            return self._build_web_development_task_tree(scenario)
        elif scenario_name == "document_analysis":
            return self._build_document_analysis_task_tree(scenario)
        else:
            return self._build_generic_task_tree(scenario)
    
    def _build_web_development_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """Web开发任务树"""
        db_task = TaskNode(
            id="db_design",
            name="数据库设计",
            description="设计用户、商品、订单等数据表结构和关系",
            agent_role="database_engineer",
            dependencies=[],
            io_contract=IOContract(
                inputs={"requirements": "业务需求文档", "tech_spec": "技术规格"},
                outputs={"schema": "数据库Schema", "migrations": "迁移脚本"}
            )
        )
        
        backend_task = TaskNode(
            id="backend_api",
            name="后端API开发",
            description="实现用户认证、商品管理、订单处理等RESTful API",
            agent_role="backend_developer",
            dependencies=["db_design"],
            io_contract=IOContract(
                inputs={"db_schema": "数据库Schema", "api_spec": "API接口文档"},
                outputs={"api_code": "后端代码", "api_docs": "API文档", "unit_tests": "单元测试"}
            )
        )
        
        frontend_task = TaskNode(
            id="frontend_ui",
            name="前端界面开发",
            description="开发用户注册、商品浏览、购物车、结算等页面",
            agent_role="frontend_developer",
            dependencies=["backend_api"],
            io_contract=IOContract(
                inputs={"api_docs": "API文档", "design_mock": "设计稿"},
                outputs={"frontend_code": "前端代码", "build_artifacts": "构建产物"}
            )
        )
        
        integration_task = TaskNode(
            id="integration_test",
            name="集成测试",
            description="端到端测试、性能测试、安全测试",
            agent_role="qa_engineer",
            dependencies=["frontend_ui", "backend_api"],
            io_contract=IOContract(
                inputs={"frontend_code": "前端代码", "backend_code": "后端代码", "test_plan": "测试计划"},
                outputs={"test_report": "测试报告", "bug_list": "Bug列表"}
            )
        )
        
        root = TaskNode(
            id="web_project",
            name="Web应用开发项目",
            description="完整的电商Web应用开发",
            agent_role="orchestrator",
            dependencies=[],
            io_contract=IOContract(
                inputs={"requirements": "需求文档"},
                outputs={"deployed_app": "已部署的应用", "documentation": "完整文档"}
            ),
            sub_tasks=[db_task, backend_task, frontend_task, integration_task]
        )
        
        return root
    
    def _build_document_analysis_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """文档分析任务树"""
        info_extract = TaskNode(
            id="info_extraction",
            name="信息提取",
            description="提取合同中的关键信息：当事人、金额、期限、关键日期",
            agent_role="information_extractor",
            dependencies=[],
            io_contract=IOContract(
                inputs={"document": "原始合同文档"},
                outputs={"key_info": "关键信息结构化数据", "entities": "实体关系图"}
            )
        )
        
        risk_identify = TaskNode(
            id="risk_identification",
            name="风险识别",
            description="识别合同中的风险条款、模糊表述、不利条件",
            agent_role="risk_analyst",
            dependencies=[],
            io_contract=IOContract(
                inputs={"document": "原始合同文档"},
                outputs={"risk_items": "风险项列表", "risk_scores": "风险评分", "risk_level": "风险等级"}
            )
        )
        
        compliance_check = TaskNode(
            id="compliance_check",
            name="合规检查",
            description="检查合同条款是否符合法律法规和公司政策",
            agent_role="compliance_officer",
            dependencies=["info_extraction", "risk_identification"],
            io_contract=IOContract(
                inputs={"key_info": "关键信息", "risk_items": "风险项", "policies": "公司政策"},
                outputs={"compliance_report": "合规报告", "violations": "违规项", "recommendations": "修改建议"}
            )
        )
        
        summary_gen = TaskNode(
            id="summary_generation",
            name="摘要生成",
            description="生成合同摘要报告，供管理层快速审阅",
            agent_role="summary_writer",
            dependencies=["info_extraction", "risk_identification", "compliance_check"],
            io_contract=IOContract(
                inputs={"key_info": "关键信息", "risk_report": "风险报告", "compliance_report": "合规报告"},
                outputs={"exec_summary": "执行摘要", "decision_points": "决策要点"}
            )
        )
        
        root = TaskNode(
            id="document_analysis",
            name="合同文档分析",
            description="多维度分析复杂合同文档",
            agent_role="orchestrator",
            dependencies=[],
            io_contract=IOContract(
                inputs={"document": "合同文档"},
                outputs={"analysis_report": "完整分析报告", "summary": "执行摘要"}
            ),
            sub_tasks=[info_extract, risk_identify, compliance_check, summary_gen]
        )
        
        return root
    
    def _build_generic_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """通用任务树"""
        sub_tasks = [
            TaskNode(
                id="task_1",
                name="子任务1",
                description="第一个并行子任务",
                agent_role="specialist_a",
                dependencies=[],
                io_contract=IOContract(
                    inputs={"input": "任务输入"},
                    outputs={"result_1": "子任务1结果"}
                )
            ),
            TaskNode(
                id="task_2",
                name="子任务2",
                description="第二个并行子任务",
                agent_role="specialist_b",
                dependencies=[],
                io_contract=IOContract(
                    inputs={"input": "任务输入"},
                    outputs={"result_2": "子任务2结果"}
                )
            ),
            TaskNode(
                id="integration",
                name="结果整合",
                description="整合各子任务结果",
                agent_role="integrator",
                dependencies=["task_1", "task_2"],
                io_contract=IOContract(
                    inputs={"result_1": "子任务1结果", "result_2": "子任务2结果"},
                    outputs={"final_result": "最终结果"}
                )
            )
        ]
        
        root = TaskNode(
            id="main_task",
            name=scenario.get("name", "主任务"),
            description=scenario.get("description", "协作任务"),
            agent_role="orchestrator",
            dependencies=[],
            io_contract=IOContract(
                inputs={"input": "任务输入"},
                outputs={"output": "任务输出"}
            ),
            sub_tasks=sub_tasks
        )
        
        return root
    
    def get_communication_protocol(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """获取通信协议"""
        message_types = [
            MessageType(
                name="TaskAssignment",
                purpose="协调器向专家Agent分配具体任务",
                fields=[
                    MessageField("task_id", "string", True, "任务唯一标识"),
                    MessageField("task_description", "string", True, "任务描述"),
                    MessageField("input_data", "object", False, "任务输入数据"),
                    MessageField("deadline", "string", False, "任务截止时间"),
                    MessageField("dependencies", "array", False, "依赖任务ID列表")
                ],
                sender_roles=["orchestrator"],
                receiver_roles=["frontend_developer", "backend_developer", "database_engineer", 
                               "qa_engineer", "information_extractor", "risk_analyst", 
                               "compliance_officer", "summary_writer"]
            ),
            MessageType(
                name="ProgressUpdate",
                purpose="专家Agent向协调器汇报任务进度",
                fields=[
                    MessageField("task_id", "string", True, "任务唯一标识"),
                    MessageField("status", "string", True, "状态: pending/running/completed/failed"),
                    MessageField("progress_percent", "number", False, "完成百分比"),
                    MessageField("message", "string", False, "进度描述信息")
                ],
                sender_roles=["frontend_developer", "backend_developer", "database_engineer", 
                             "qa_engineer", "information_extractor", "risk_analyst", 
                             "compliance_officer", "summary_writer"],
                receiver_roles=["orchestrator"]
            ),
            MessageType(
                name="ResultSubmit",
                purpose="专家Agent提交任务完成结果",
                fields=[
                    MessageField("task_id", "string", True, "任务唯一标识"),
                    MessageField("result_data", "object", True, "任务输出结果"),
                    MessageField("quality_metrics", "object", False, "质量指标数据"),
                    MessageField("next_steps", "array", False, "建议的后续步骤")
                ],
                sender_roles=["frontend_developer", "backend_developer", "database_engineer", 
                             "qa_engineer", "information_extractor", "risk_analyst", 
                             "compliance_officer", "summary_writer"],
                receiver_roles=["orchestrator"]
            ),
            MessageType(
                name="DependencyRequest",
                purpose="专家Agent请求其他任务的输出作为输入",
                fields=[
                    MessageField("from_task", "string", True, "请求者任务ID"),
                    MessageField("to_task", "string", True, "被请求任务ID"),
                    MessageField("required_data", "array", True, "需要的数据字段列表")
                ],
                sender_roles=["frontend_developer", "backend_developer", "database_engineer", 
                             "qa_engineer", "information_extractor", "risk_analyst", 
                             "compliance_officer", "summary_writer"],
                receiver_roles=["orchestrator", "*"]
            ),
            MessageType(
                name="ErrorReport",
                purpose="报告执行过程中的错误",
                fields=[
                    MessageField("task_id", "string", True, "任务唯一标识"),
                    MessageField("error_type", "string", True, "错误类型"),
                    MessageField("error_message", "string", True, "错误详情"),
                    MessageField("can_retry", "boolean", False, "是否可重试")
                ],
                sender_roles=["*"],
                receiver_roles=["orchestrator"]
            )
        ]
        
        sequence_diagram = [
            {"step": "1", "from": "orchestrator", "to": "specialist_a", "message": "TaskAssignment", "description": "分配任务A"},
            {"step": "2", "from": "orchestrator", "to": "specialist_b", "message": "TaskAssignment", "description": "分配任务B"},
            {"step": "3", "from": "specialist_a", "to": "orchestrator", "message": "ProgressUpdate", "description": "报告任务A进度"},
            {"step": "4", "from": "specialist_b", "to": "orchestrator", "message": "ProgressUpdate", "description": "报告任务B进度"},
            {"step": "5", "from": "specialist_a", "to": "orchestrator", "message": "ResultSubmit", "description": "提交任务A结果"},
            {"step": "6", "from": "specialist_b", "to": "orchestrator", "message": "ResultSubmit", "description": "提交任务B结果"},
            {"step": "7", "from": "orchestrator", "to": "integrator", "message": "TaskAssignment", "description": "分配整合任务"},
            {"step": "8", "from": "integrator", "to": "orchestrator", "message": "ResultSubmit", "description": "提交最终结果"}
        ]
        
        retry_policy = RetryPolicy(
            max_attempts=3,
            backoff_strategy="exponential",
            retry_on_errors=["timeout_error", "resource_unavailable", "rate_limit_exceeded"]
        )
        
        fallback_paths = [
            FallbackPath(
                trigger_condition="专家Agent连续失败超过最大重试次数",
                fallback_action="重新分配任务给备用专家Agent或调整任务粒度",
                responsible_agent="orchestrator"
            ),
            FallbackPath(
                trigger_condition="依赖任务结果不可用",
                fallback_action="使用默认值或简化处理，标记为待人工确认",
                responsible_agent="orchestrator"
            ),
            FallbackPath(
                trigger_condition="整合时发现子任务结果冲突",
                fallback_action="请求相关专家重新检查或标记为待仲裁",
                responsible_agent="orchestrator"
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
        """模拟执行 - 体现分工协作流程"""
        scenario_name = scenario.get("name", "")
        events = []
        timestamp = 1
        
        if scenario_name == "web_development":
            events.extend(self._simulate_web_development(scenario, timestamp))
        elif scenario_name == "document_analysis":
            events.extend(self._simulate_document_analysis(scenario, timestamp))
        else:
            events.extend(self._simulate_generic(scenario, timestamp))
        
        return events
    
    def _simulate_web_development(self, scenario: Dict[str, Any], start_ts: int) -> List[ExecutionEvent]:
        """模拟Web开发场景"""
        ts = start_ts
        events = []
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="database_engineer",
            message="分配数据库设计任务: 根据需求设计用户、商品、订单表结构",
            metadata={"task_id": "db_design", "deadline": "T+2 days"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ACCEPT",
            sender="database_engineer",
            receiver="orchestrator",
            message="接受数据库设计任务，开始分析需求",
            metadata={"task_id": "db_design", "status": "running"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="PROGRESS_UPDATE",
            sender="database_engineer",
            receiver="orchestrator",
            message="数据库设计进度: 30% - 已完成用户表和商品表初稿",
            metadata={"task_id": "db_design", "progress_percent": 30}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="database_engineer",
            receiver="orchestrator",
            message="数据库设计完成: 包含5张表、完整的索引设计和迁移脚本",
            metadata={
                "task_id": "db_design", 
                "status": "completed",
                "outputs": ["users_table", "products_table", "orders_table", "migrations.sql"]
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="backend_developer",
            message="分配后端API开发任务: 基于数据库Schema开发RESTful API",
            metadata={"task_id": "backend_api", "depends_on": ["db_design"]}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="DEPENDENCY_REQUEST",
            sender="backend_developer",
            receiver="orchestrator",
            message="请求数据库Schema用于API开发",
            metadata={"from_task": "backend_api", "required_data": ["db_schema"]}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="DATA_FORWARD",
            sender="orchestrator",
            receiver="backend_developer",
            message="转发数据库Schema",
            metadata={"task_id": "db_design", "data_type": "db_schema"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="PROGRESS_UPDATE",
            sender="backend_developer",
            receiver="orchestrator",
            message="后端API开发进度: 50% - 用户认证和商品管理API已完成",
            metadata={"task_id": "backend_api", "progress_percent": 50}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="backend_developer",
            receiver="orchestrator",
            message="后端API开发完成: 20个API端点、完整的单元测试",
            metadata={
                "task_id": "backend_api",
                "status": "completed",
                "api_count": 20,
                "test_coverage": "85%"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="frontend_developer",
            message="分配前端界面开发任务: 基于API文档开发用户界面",
            metadata={"task_id": "frontend_ui", "depends_on": ["backend_api"]}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="PROGRESS_UPDATE",
            sender="frontend_developer",
            receiver="orchestrator",
            message="前端开发进度: 60% - 商品列表和详情页已完成",
            metadata={"task_id": "frontend_ui", "progress_percent": 60}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="frontend_developer",
            receiver="orchestrator",
            message="前端开发完成: 响应式设计、适配移动端",
            metadata={
                "task_id": "frontend_ui",
                "status": "completed",
                "pages": 8
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="qa_engineer",
            message="分配集成测试任务: 端到端测试、性能测试",
            metadata={"task_id": "integration_test", "depends_on": ["frontend_ui", "backend_api"]}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="PROGRESS_UPDATE",
            sender="qa_engineer",
            receiver="orchestrator",
            message="测试进度: 80% - 功能测试通过，性能测试进行中",
            metadata={"task_id": "integration_test", "progress_percent": 80}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="qa_engineer",
            receiver="orchestrator",
            message="集成测试完成: 50个测试用例全部通过",
            metadata={
                "task_id": "integration_test",
                "status": "completed",
                "test_cases": 50,
                "pass_rate": "100%"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="WORKFLOW_COMPLETE",
            sender="orchestrator",
            receiver="system",
            message="Web应用开发流程完成，所有任务已交付",
            metadata={
                "total_tasks": 4,
                "completed_tasks": 4,
                "final_status": "success"
            }
        ))
        
        return events
    
    def _simulate_document_analysis(self, scenario: Dict[str, Any], start_ts: int) -> List[ExecutionEvent]:
        """模拟文档分析场景"""
        ts = start_ts
        events = []
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="information_extractor",
            message="分配信息提取任务: 从合同中提取关键信息",
            metadata={"task_id": "info_extraction"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="risk_analyst",
            message="分配风险识别任务: 识别合同中的风险条款",
            metadata={"task_id": "risk_identification"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="PROGRESS_UPDATE",
            sender="information_extractor",
            receiver="orchestrator",
            message="信息提取进度: 70% - 已识别当事人、金额、期限",
            metadata={"task_id": "info_extraction", "progress_percent": 70}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="PROGRESS_UPDATE",
            sender="risk_analyst",
            receiver="orchestrator",
            message="风险识别进度: 50% - 已发现3个潜在风险点",
            metadata={"task_id": "risk_identification", "progress_percent": 50, "risks_found": 3}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="information_extractor",
            receiver="orchestrator",
            message="信息提取完成: 提取到5个主要实体和20个关键日期",
            metadata={
                "task_id": "info_extraction",
                "status": "completed",
                "entities_extracted": 5,
                "key_dates": 20
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="risk_analyst",
            receiver="orchestrator",
            message="风险识别完成: 发现5个风险点，其中2个为高风险",
            metadata={
                "task_id": "risk_identification",
                "status": "completed",
                "total_risks": 5,
                "high_risk_count": 2
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="compliance_officer",
            message="分配合规检查任务: 检查合同是否符合法规和公司政策",
            metadata={"task_id": "compliance_check", "depends_on": ["info_extraction", "risk_identification"]}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="compliance_officer",
            receiver="orchestrator",
            message="合规检查完成: 发现1项轻微违规，建议修改",
            metadata={
                "task_id": "compliance_check",
                "status": "completed",
                "violations": 1,
                "severity": "low"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="summary_writer",
            message="分配摘要生成任务: 整合所有分析结果生成执行摘要",
            metadata={"task_id": "summary_generation", "depends_on": ["info_extraction", "risk_identification", "compliance_check"]}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="summary_writer",
            receiver="orchestrator",
            message="摘要生成完成: 包含关键信息、风险评估、合规建议",
            metadata={
                "task_id": "summary_generation",
                "status": "completed",
                "summary_length": "3页"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="WORKFLOW_COMPLETE",
            sender="orchestrator",
            receiver="system",
            message="文档分析流程完成",
            metadata={
                "total_tasks": 4,
                "completed_tasks": 4,
                "risks_identified": 5,
                "final_status": "success"
            }
        ))
        
        return events
    
    def _simulate_generic(self, scenario: Dict[str, Any], start_ts: int) -> List[ExecutionEvent]:
        """通用模拟"""
        ts = start_ts
        events = []
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="specialist_a",
            message="分配子任务1",
            metadata={"task_id": "task_1"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="specialist_b",
            message="分配子任务2",
            metadata={"task_id": "task_2"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="specialist_a",
            receiver="orchestrator",
            message="子任务1完成",
            metadata={"task_id": "task_1", "status": "completed"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="specialist_b",
            receiver="orchestrator",
            message="子任务2完成",
            metadata={"task_id": "task_2", "status": "completed"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="TASK_ASSIGN",
            sender="orchestrator",
            receiver="integrator",
            message="分配整合任务",
            metadata={"task_id": "integration"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="RESULT_SUBMIT",
            sender="integrator",
            receiver="orchestrator",
            message="整合完成",
            metadata={"task_id": "integration", "status": "completed"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="WORKFLOW_COMPLETE",
            sender="orchestrator",
            receiver="system",
            message="协作流程完成",
            metadata={"total_tasks": 3, "final_status": "success"}
        ))
        
        return events
    
    def _get_task_tree_description(self) -> str:
        return """分工协作模式的任务树特点：
- 根节点：协调器负责整体任务分配和结果整合
- 叶节点：各专业专家Agent负责具体子任务
- 并行执行：无依赖的子任务可以并行处理
- 依赖图：子任务之间通过依赖关系确定执行顺序
- 最终整合：所有子任务完成后进行结果整合"""
    
    def _get_agent_roles(self) -> List[Dict[str, str]]:
        return [
            {"role": "orchestrator", "description": "任务协调器，负责任务分配、进度监控、结果整合"},
            {"role": "frontend_developer", "description": "前端开发专家"},
            {"role": "backend_developer", "description": "后端开发专家"},
            {"role": "database_engineer", "description": "数据库设计专家"},
            {"role": "qa_engineer", "description": "质量保证专家"},
            {"role": "information_extractor", "description": "信息提取专家"},
            {"role": "risk_analyst", "description": "风险分析专家"},
            {"role": "compliance_officer", "description": "合规检查专家"},
            {"role": "summary_writer", "description": "摘要撰写专家"}
        ]
    
    def _generate_summary(self, scenario: Dict[str, Any], events: List[ExecutionEvent]) -> str:
        scenario_name = scenario.get("name", "unknown")
        
        completed_count = sum(1 for e in events if e.event_type == "RESULT_SUBMIT")
        workflow_events = [e for e in events if e.event_type == "WORKFLOW_COMPLETE"]
        
        status = "success" if workflow_events else "unknown"
        
        return f"""【分工协作模式执行摘要】

场景名称: {scenario_name}
场景描述: {scenario.get('description', 'N/A')}

执行统计:
- 总事件数: {len(events)}
- 子任务完成数: {completed_count}
- 最终状态: {status}

协作特点:
- 多专家并行处理
- 协调器统一调度
- 按依赖关系执行
- 结果整合输出

适用场景建议:
- 需要多领域专业知识的复杂任务
- 可以拆分为独立子任务的工作
- 需要结果整合的分析类任务"""
