"""
竞争博弈模式实现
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


class CompetitionPattern(BasePattern):
    """竞争博弈模式
    
    适用场景：需要多个Agent从不同角度独立评估同一问题，通过竞争对比选择最优方案
    特点：独立评估、竞争性对比、投票决策、仲裁机制
    """
    
    mode = "competition"
    applicable_scenarios = [
        {
            "name": "产品创意评估",
            "description": "多个专家从不同维度(市场、技术、商业)独立评估产品创意",
            "key_characteristics": "多视角评估、独立评分、投票决策"
        },
        {
            "name": "方案设计竞争",
            "description": "多个设计师/工程师独立设计解决方案，对比选择最优",
            "key_characteristics": "独立设计、客观评分、专家评审"
        },
        {
            "name": "投资决策评估",
            "description": "多个投资分析师独立评估投资机会，通过投票做出决策",
            "key_characteristics": "独立分析、风险评估、集体决策"
        }
    ]
    
    def get_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """构建竞争博弈模式的任务树"""
        scenario_name = scenario.get("name", "")
        
        if scenario_name == "idea_evaluation":
            return self._build_idea_evaluation_task_tree(scenario)
        elif scenario_name == "solution_design":
            return self._build_solution_design_task_tree(scenario)
        else:
            return self._build_generic_task_tree(scenario)
    
    def _build_idea_evaluation_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """创意评估任务树"""
        market_analyst = TaskNode(
            id="market_evaluation",
            name="市场分析评估",
            description="从市场角度评估创意：市场规模、竞争格局、增长潜力",
            agent_role="market_analyst",
            dependencies=[],
            io_contract=IOContract(
                inputs={"idea": "产品创意描述", "market_data": "市场数据"},
                outputs={"market_score": "市场评分", "market_analysis": "市场分析报告", "risks": "市场风险"}
            )
        )
        
        tech_analyst = TaskNode(
            id="tech_evaluation",
            name="技术可行性评估",
            description="从技术角度评估创意：技术难度、实现成本、技术风险",
            agent_role="tech_analyst",
            dependencies=[],
            io_contract=IOContract(
                inputs={"idea": "产品创意描述", "tech_stack": "技术栈现状"},
                outputs={"tech_score": "技术评分", "tech_analysis": "技术分析报告", "implementation_plan": "实现计划"}
            )
        )
        
        business_analyst = TaskNode(
            id="business_evaluation",
            name="商业价值评估",
            description="从商业角度评估创意：ROI、盈利模式、成本估算",
            agent_role="business_analyst",
            dependencies=[],
            io_contract=IOContract(
                inputs={"idea": "产品创意描述", "financial_data": "财务数据"},
                outputs={"business_score": "商业评分", "financial_model": "财务模型", "recommendation": "投资建议"}
            )
        )
        
        comparison = TaskNode(
            id="comparison",
            name="方案对比",
            description="汇总各专家评估结果，进行横向对比",
            agent_role="comparison_agent",
            dependencies=["market_evaluation", "tech_evaluation", "business_evaluation"],
            io_contract=IOContract(
                inputs={
                    "market_result": "市场评估结果",
                    "tech_result": "技术评估结果",
                    "business_result": "商业评估结果"
                },
                outputs={
                    "comparison_matrix": "对比矩阵",
                    "weighted_scores": "加权评分",
                    "summary": "汇总分析"
                }
            )
        )
        
        voting = TaskNode(
            id="voting",
            name="投票决策",
            description="专家投票，选择是否通过该创意",
            agent_role="voting_coordinator",
            dependencies=["comparison"],
            io_contract=IOContract(
                inputs={"comparison_result": "对比结果", "voters": "投票人列表"},
                outputs={
                    "votes": "投票结果",
                    "final_decision": "最终决策",
                    "vote_breakdown": "投票详情"
                }
            )
        )
        
        arbitration = TaskNode(
            id="arbitration",
            name="仲裁机制",
            description="当投票结果接近或存在争议时的仲裁机制",
            agent_role="arbitrator",
            dependencies=[],
            io_contract=IOContract(
                inputs={"controversial_result": "有争议的结果", "arguments": "各方论点"},
                outputs={
                    "arbitration_decision": "仲裁决策",
                    "arbitration_rationale": "仲裁理由"
                }
            )
        )
        
        root = TaskNode(
            id="idea_evaluation_workflow",
            name="创意评估工作流",
            description="多专家竞争性评估产品创意",
            agent_role="orchestrator",
            dependencies=[],
            io_contract=IOContract(
                inputs={"idea": "产品创意", "criteria": "评估标准"},
                outputs={"final_decision": "最终决策", "evaluation_report": "完整评估报告"}
            ),
            sub_tasks=[market_analyst, tech_analyst, business_analyst, comparison, voting, arbitration]
        )
        
        return root
    
    def _build_solution_design_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """方案设计任务树"""
        designer_a = TaskNode(
            id="designer_a",
            name="设计师A方案",
            description="设计师A独立设计解决方案",
            agent_role="designer_a",
            dependencies=[],
            io_contract=IOContract(
                inputs={"problem": "问题描述", "constraints": "约束条件"},
                outputs={
                    "solution": "解决方案",
                    "design_doc": "设计文档",
                    "estimated_cost": "估算成本",
                    "estimated_time": "估算时间"
                }
            )
        )
        
        designer_b = TaskNode(
            id="designer_b",
            name="设计师B方案",
            description="设计师B独立设计解决方案",
            agent_role="designer_b",
            dependencies=[],
            io_contract=IOContract(
                inputs={"problem": "问题描述", "constraints": "约束条件"},
                outputs={
                    "solution": "解决方案",
                    "design_doc": "设计文档",
                    "estimated_cost": "估算成本",
                    "estimated_time": "估算时间"
                }
            )
        )
        
        designer_c = TaskNode(
            id="designer_c",
            name="设计师C方案",
            description="设计师C独立设计解决方案",
            agent_role="designer_c",
            dependencies=[],
            io_contract=IOContract(
                inputs={"problem": "问题描述", "constraints": "约束条件"},
                outputs={
                    "solution": "解决方案",
                    "design_doc": "设计文档",
                    "estimated_cost": "估算成本",
                    "estimated_time": "估算时间"
                }
            )
        )
        
        evaluation = TaskNode(
            id="solution_evaluation",
            name="方案评估",
            description="评审团对所有方案进行独立评估",
            agent_role="review_panel",
            dependencies=["designer_a", "designer_b", "designer_c"],
            io_contract=IOContract(
                inputs={
                    "solutions": "所有方案列表",
                    "evaluation_criteria": "评估标准"
                },
                outputs={
                    "individual_scores": "各评审员评分",
                    "average_scores": "平均评分",
                    "rankings": "排名"
                }
            )
        )
        
        comparison = TaskNode(
            id="solution_comparison",
            name="方案对比",
            description="多维度对比各方案的优劣势",
            agent_role="comparison_agent",
            dependencies=["solution_evaluation"],
            io_contract=IOContract(
                inputs={
                    "evaluation_result": "评估结果",
                    "solutions": "方案详情"
                },
                outputs={
                    "pros_cons": "优缺点列表",
                    "trade_offs": "权衡分析",
                    "recommendation": "推荐方案"
                }
            )
        )
        
        final_selection = TaskNode(
            id="final_selection",
            name="最终选择",
            description="根据评估和对比结果，选择最终方案",
            agent_role="decision_maker",
            dependencies=["solution_comparison"],
            io_contract=IOContract(
                inputs={
                    "comparison": "对比结果",
                    "recommendation": "推荐方案"
                },
                outputs={
                    "selected_solution": "选定方案",
                    "selection_rationale": "选择理由",
                    "next_steps": "后续步骤"
                }
            )
        )
        
        root = TaskNode(
            id="solution_design_workflow",
            name="方案设计竞争工作流",
            description="多设计师竞争性设计解决方案",
            agent_role="orchestrator",
            dependencies=[],
            io_contract=IOContract(
                inputs={"problem": "问题描述", "constraints": "约束条件"},
                outputs={"selected_solution": "最终方案", "selection_report": "选择报告"}
            ),
            sub_tasks=[designer_a, designer_b, designer_c, evaluation, comparison, final_selection]
        )
        
        return root
    
    def _build_generic_task_tree(self, scenario: Dict[str, Any]) -> TaskNode:
        """通用竞争任务树"""
        competitor_tasks = [
            TaskNode(
                id=f"competitor_{i+1}",
                name=f"竞争者{i+1}",
                description=f"竞争者{i+1}独立完成任务",
                agent_role=f"competitor_{i+1}",
                dependencies=[],
                io_contract=IOContract(
                    inputs={"input": "任务输入"},
                    outputs={"result": "竞争结果", "metadata": "附加信息"}
                )
            )
            for i in range(3)
        ]
        
        evaluation_task = TaskNode(
            id="evaluation",
            name="结果评估",
            description="对所有竞争者结果进行评估",
            agent_role="evaluator",
            dependencies=[t.id for t in competitor_tasks],
            io_contract=IOContract(
                inputs={"results": "所有竞争者结果", "criteria": "评估标准"},
                outputs={"scores": "评分", "rankings": "排名"}
            )
        )
        
        voting_task = TaskNode(
            id="voting",
            name="投票决策",
            description="通过投票选择最终方案",
            agent_role="voting_coordinator",
            dependencies=["evaluation"],
            io_contract=IOContract(
                inputs={"evaluation_result": "评估结果"},
                outputs={"vote_result": "投票结果", "winner": "胜出者"}
            )
        )
        
        root = TaskNode(
            id="competition_workflow",
            name=scenario.get("name", "竞争任务"),
            description=scenario.get("description", "竞争性任务"),
            agent_role="orchestrator",
            dependencies=[],
            io_contract=IOContract(
                inputs={"input": "任务输入"},
                outputs={"winner": "胜出者", "report": "竞争报告"}
            ),
            sub_tasks=competitor_tasks + [evaluation_task, voting_task]
        )
        
        return root
    
    def get_communication_protocol(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """获取竞争博弈通信协议"""
        message_types = [
            MessageType(
                name="CompetitionStart",
                purpose="宣布竞争开始，告知所有竞争者任务要求",
                fields=[
                    MessageField("competition_id", "string", True, "竞争唯一标识"),
                    MessageField("task_description", "string", True, "任务描述"),
                    MessageField("evaluation_criteria", "object", True, "评估标准"),
                    MessageField("deadline", "string", False, "截止时间"),
                    MessageField("competitors", "array", True, "竞争者列表")
                ],
                sender_roles=["orchestrator"],
                receiver_roles=["market_analyst", "tech_analyst", "business_analyst", 
                               "designer_a", "designer_b", "designer_c", "competitor_*"]
            ),
            MessageType(
                name="Submission",
                purpose="竞争者提交自己的结果",
                fields=[
                    MessageField("competition_id", "string", True, "竞争唯一标识"),
                    MessageField("submitter", "string", True, "提交者身份"),
                    MessageField("result_data", "object", True, "结果数据"),
                    MessageField("supporting_docs", "array", False, "支撑文档列表"),
                    MessageField("timestamp", "string", True, "提交时间戳")
                ],
                sender_roles=["market_analyst", "tech_analyst", "business_analyst", 
                             "designer_a", "designer_b", "designer_c", "competitor_*"],
                receiver_roles=["orchestrator", "evaluator"]
            ),
            MessageType(
                name="EvaluationRequest",
                purpose="请求评审团对提交结果进行评估",
                fields=[
                    MessageField("competition_id", "string", True, "竞争唯一标识"),
                    MessageField("submissions", "array", True, "所有提交结果"),
                    MessageField("evaluation_criteria", "object", True, "评估标准"),
                    MessageField("anonymous", "boolean", False, "是否匿名评估")
                ],
                sender_roles=["orchestrator"],
                receiver_roles=["review_panel", "evaluator"]
            ),
            MessageType(
                name="EvaluationResult",
                purpose="评审员提交评估结果",
                fields=[
                    MessageField("competition_id", "string", True, "竞争唯一标识"),
                    MessageField("evaluator", "string", True, "评审员身份"),
                    MessageField("scores", "object", True, "对每个提交的评分"),
                    MessageField("comments", "object", False, "评语"),
                    MessageField("ranking", "array", False, "个人排名")
                ],
                sender_roles=["review_panel", "evaluator"],
                receiver_roles=["orchestrator", "voting_coordinator"]
            ),
            MessageType(
                name="VoteRequest",
                purpose="请求投票",
                fields=[
                    MessageField("competition_id", "string", True, "竞争唯一标识"),
                    MessageField("candidates", "array", True, "候选列表"),
                    MessageField("voting_rules", "object", True, "投票规则"),
                    MessageField("tiebreaker", "string", False, "平局处理方式")
                ],
                sender_roles=["orchestrator", "voting_coordinator"],
                receiver_roles=["voters", "review_panel"]
            ),
            MessageType(
                name="Vote",
                purpose="单个投票",
                fields=[
                    MessageField("competition_id", "string", True, "竞争唯一标识"),
                    MessageField("voter", "string", True, "投票者身份"),
                    MessageField("vote_choice", "string", True, "投票选择"),
                    MessageField("justification", "string", False, "投票理由")
                ],
                sender_roles=["voters", "review_panel"],
                receiver_roles=["voting_coordinator"]
            ),
            MessageType(
                name="ArbitrationRequest",
                purpose="请求仲裁",
                fields=[
                    MessageField("competition_id", "string", True, "竞争唯一标识"),
                    MessageField("issue", "string", True, "争议问题"),
                    MessageField("parties", "array", True, "争议方"),
                    MessageField("evidence", "object", False, "相关证据")
                ],
                sender_roles=["orchestrator", "voting_coordinator"],
                receiver_roles=["arbitrator"]
            ),
            MessageType(
                name="ArbitrationDecision",
                purpose="仲裁决策",
                fields=[
                    MessageField("competition_id", "string", True, "竞争唯一标识"),
                    MessageField("decision", "string", True, "仲裁决策"),
                    MessageField("rationale", "string", True, "决策理由"),
                    MessageField("binding", "boolean", True, "是否具有约束力")
                ],
                sender_roles=["arbitrator"],
                receiver_roles=["orchestrator", "all_participants"]
            ),
            MessageType(
                name="CompetitionResult",
                purpose="最终竞争结果公告",
                fields=[
                    MessageField("competition_id", "string", True, "竞争唯一标识"),
                    MessageField("winner", "string", True, "胜出者"),
                    MessageField("final_scores", "object", False, "最终评分"),
                    MessageField("voting_details", "object", False, "投票详情"),
                    MessageField("next_steps", "array", False, "后续步骤")
                ],
                sender_roles=["orchestrator"],
                receiver_roles=["all_participants"]
            )
        ]
        
        sequence_diagram = [
            {"step": "1", "from": "orchestrator", "to": "all_competitors", "message": "CompetitionStart", "description": "宣布竞争开始"},
            {"step": "2", "from": "competitor_a", "to": "orchestrator", "message": "Submission", "description": "提交方案A"},
            {"step": "3", "from": "competitor_b", "to": "orchestrator", "message": "Submission", "description": "提交方案B"},
            {"step": "4", "from": "competitor_c", "to": "orchestrator", "message": "Submission", "description": "提交方案C"},
            {"step": "5", "from": "orchestrator", "to": "review_panel", "message": "EvaluationRequest", "description": "请求评估所有方案"},
            {"step": "6", "from": "reviewer_1", "to": "orchestrator", "message": "EvaluationResult", "description": "评审员1提交评估"},
            {"step": "7", "from": "reviewer_2", "to": "orchestrator", "message": "EvaluationResult", "description": "评审员2提交评估"},
            {"step": "8", "from": "orchestrator", "to": "voters", "message": "VoteRequest", "description": "基于评估结果请求投票"},
            {"step": "9", "from": "voter_1", "to": "voting_coordinator", "message": "Vote", "description": "投票1"},
            {"step": "10", "from": "voter_2", "to": "voting_coordinator", "message": "Vote", "description": "投票2"},
            {"step": "11", "from": "voting_coordinator", "to": "orchestrator", "message": "CompetitionResult", "description": "汇总投票结果"},
            {"step": "12", "from": "orchestrator", "to": "all_participants", "message": "CompetitionResult", "description": "公布最终结果"}
        ]
        
        retry_policy = RetryPolicy(
            max_attempts=1,
            backoff_strategy="none",
            retry_on_errors=[]
        )
        
        fallback_paths = [
            FallbackPath(
                trigger_condition="竞争者在截止时间前未提交",
                fallback_action="标记为弃权，不影响其他竞争者继续",
                responsible_agent="orchestrator"
            ),
            FallbackPath(
                trigger_condition="投票结果出现平局",
                fallback_action="触发仲裁机制，由仲裁者做出最终决策",
                responsible_agent="arbitrator"
            ),
            FallbackPath(
                trigger_condition="评审员评分差异过大(标准差超过阈值)",
                fallback_action="请求评审员重新评估或增加额外评审员",
                responsible_agent="orchestrator"
            ),
            FallbackPath(
                trigger_condition="竞争者对评估结果提出异议",
                fallback_action="启动争议解决流程，由仲裁者审查",
                responsible_agent="arbitrator"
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
        """模拟执行 - 体现竞争博弈流程"""
        scenario_name = scenario.get("name", "")
        events = []
        timestamp = 1
        
        if scenario_name == "idea_evaluation":
            events.extend(self._simulate_idea_evaluation(scenario, timestamp))
        elif scenario_name == "solution_design":
            events.extend(self._simulate_solution_design(scenario, timestamp))
        else:
            events.extend(self._simulate_generic(scenario, timestamp))
        
        return events
    
    def _simulate_idea_evaluation(self, scenario: Dict[str, Any], start_ts: int) -> List[ExecutionEvent]:
        """模拟创意评估场景"""
        ts = start_ts
        events = []
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="COMPETITION_START",
            sender="orchestrator",
            receiver="all_analysts",
            message="创意评估开始：评估'AI驱动的智能客服系统'创意",
            metadata={
                "competition_id": "EVAL-2024-001",
                "idea": "AI驱动的智能客服系统",
                "criteria": ["市场潜力", "技术可行性", "商业价值", "团队能力"],
                "deadline": "3个工作日"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="SUBMISSION",
            sender="market_analyst",
            receiver="orchestrator",
            message="市场分析完成：目标市场规模500亿/年，年增长率25%",
            metadata={
                "competition_id": "EVAL-2024-001",
                "submitter": "market_analyst",
                "market_score": 85,
                "market_size": "500亿/年",
                "growth_rate": "25%",
                "competitive_landscape": "中等竞争"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="SUBMISSION",
            sender="tech_analyst",
            receiver="orchestrator",
            message="技术评估完成：技术难度中等，现有团队具备相关能力",
            metadata={
                "competition_id": "EVAL-2024-001",
                "submitter": "tech_analyst",
                "tech_score": 75,
                "difficulty": "medium",
                "tech_stack": ["LLM", "NLP", "Vector DB"],
                "estimated_time": "6个月"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="SUBMISSION",
            sender="business_analyst",
            receiver="orchestrator",
            message="商业评估完成：预计3年回本，ROI 180%",
            metadata={
                "competition_id": "EVAL-2024-001",
                "submitter": "business_analyst",
                "business_score": 82,
                "initial_investment": "2000万",
                "payback_period": "3年",
                "projected_roi": "180%"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="EVALUATION_REQUEST",
            sender="orchestrator",
            receiver="review_panel",
            message="请求评审团评估：基于三位分析师的报告进行综合评估",
            metadata={
                "competition_id": "EVAL-2024-001",
                "submissions": ["market", "tech", "business"],
                "anonymous": False
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="EVALUATION_RESULT",
            sender="reviewer_chief",
            receiver="orchestrator",
            message="综合评估完成：加权得分80.7分，建议进入下一阶段",
            metadata={
                "competition_id": "EVAL-2024-001",
                "evaluator": "reviewer_chief",
                "weighted_score": 80.7,
                "breakdown": {
                    "market": {"score": 85, "weight": 0.35},
                    "tech": {"score": 75, "weight": 0.30},
                    "business": {"score": 82, "weight": 0.35}
                },
                "recommendation": "approve"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE_REQUEST",
            sender="voting_coordinator",
            receiver="voting_members",
            message="投票请求：是否批准该创意立项？选项：A批准 B否决 C暂缓",
            metadata={
                "competition_id": "EVAL-2024-001",
                "candidates": ["approve", "reject", "defer"],
                "voting_rules": "简单多数",
                "quorum": "5/7"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE",
            sender="voter_1",
            receiver="voting_coordinator",
            message="投票：批准",
            metadata={
                "competition_id": "EVAL-2024-001",
                "voter": "voter_1",
                "vote_choice": "approve",
                "justification": "市场前景好，团队能力匹配"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE",
            sender="voter_2",
            receiver="voting_coordinator",
            message="投票：批准",
            metadata={
                "competition_id": "EVAL-2024-001",
                "voter": "voter_2",
                "vote_choice": "approve",
                "justification": "ROI可观，风险可控"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE",
            sender="voter_3",
            receiver="voting_coordinator",
            message="投票：暂缓",
            metadata={
                "competition_id": "EVAL-2024-001",
                "voter": "voter_3",
                "vote_choice": "defer",
                "justification": "技术风险需要进一步评估"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE",
            sender="voter_4",
            receiver="voting_coordinator",
            message="投票：批准",
            metadata={
                "competition_id": "EVAL-2024-001",
                "voter": "voter_4",
                "vote_choice": "approve"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE",
            sender="voter_5",
            receiver="voting_coordinator",
            message="投票：批准",
            metadata={
                "competition_id": "EVAL-2024-001",
                "voter": "voter_5",
                "vote_choice": "approve"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="COMPETITION_RESULT",
            sender="orchestrator",
            receiver="all_participants",
            message="最终决策：投票结果 批准4票 暂缓1票 否决0票 -> 批准立项",
            metadata={
                "competition_id": "EVAL-2024-001",
                "final_decision": "approve",
                "voting_breakdown": {
                    "approve": 4,
                    "defer": 1,
                    "reject": 0
                },
                "quorum_met": True,
                "next_steps": ["组建项目团队", "制定详细计划", "开始MVP开发"]
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="WORKFLOW_COMPLETE",
            sender="orchestrator",
            receiver="system",
            message="创意评估竞争博弈流程完成",
            metadata={
                "total_analysts": 3,
                "total_reviewers": 1,
                "total_voters": 5,
                "winner": "approve_decision",
                "final_score": 80.7,
                "final_status": "success"
            }
        ))
        
        return events
    
    def _simulate_solution_design(self, scenario: Dict[str, Any], start_ts: int) -> List[ExecutionEvent]:
        """模拟方案设计场景"""
        ts = start_ts
        events = []
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="COMPETITION_START",
            sender="orchestrator",
            receiver="all_designers",
            message="方案设计竞争开始：为用户认证系统设计架构方案",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "problem": "用户认证系统架构设计",
                "constraints": ["高可用", "安全性", "可扩展性", "成本控制"],
                "deadline": "5个工作日"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="SUBMISSION",
            sender="designer_a",
            receiver="orchestrator",
            message="方案A：基于OAuth2.0的微服务架构",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "submitter": "designer_a",
                "solution_name": "OAuth2微服务方案",
                "architecture": "microservices",
                "auth_protocol": "OAuth2.0 + OpenID Connect",
                "estimated_cost": "15万/年",
                "estimated_time": "3个月",
                "highlights": ["标准协议", "易于集成第三方", "良好的扩展性"]
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="SUBMISSION",
            sender="designer_b",
            receiver="orchestrator",
            message="方案B：基于JWT的单体服务架构",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "submitter": "designer_b",
                "solution_name": "JWT单体方案",
                "architecture": "monolithic",
                "auth_protocol": "JWT + Session",
                "estimated_cost": "8万/年",
                "estimated_time": "2个月",
                "highlights": ["实现简单", "成本低", "性能好"]
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="SUBMISSION",
            sender="designer_c",
            receiver="orchestrator",
            message="方案C：基于云服务商托管的身份认证方案",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "submitter": "designer_c",
                "solution_name": "云托管方案",
                "architecture": "serverless",
                "auth_protocol": "云厂商原生认证服务",
                "estimated_cost": "20万/年",
                "estimated_time": "1个月",
                "highlights": ["无需运维", "高可用保障", "快速上线"]
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="EVALUATION_REQUEST",
            sender="orchestrator",
            receiver="review_panel",
            message="请求评审：对三个架构方案进行多维度评估",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "submissions": ["方案A", "方案B", "方案C"],
                "criteria": ["安全性", "可扩展性", "成本", "实施时间", "运维复杂度"]
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="EVALUATION_RESULT",
            sender="review_panel",
            receiver="orchestrator",
            message="评估完成：方案综合评分",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "scores": {
                    "方案A": {"安全": 90, "扩展": 95, "成本": 60, "时间": 65, "运维": 70, "总分": 76},
                    "方案B": {"安全": 75, "扩展": 60, "成本": 95, "时间": 85, "运维": 80, "总分": 79},
                    "方案C": {"安全": 95, "扩展": 90, "成本": 50, "时间": 95, "运维": 95, "总分": 85}
                },
                "recommendation": "方案C"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE_REQUEST",
            sender="voting_coordinator",
            receiver="decision_makers",
            message="投票选择最终方案",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "candidates": ["方案A", "方案B", "方案C"],
                "voting_rules": "偏好排序投票"
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE",
            sender="decision_maker_1",
            receiver="voting_coordinator",
            message="投票：C > A > B",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "voter": "decision_maker_1",
                "vote_choice": ["方案C", "方案A", "方案B"]
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE",
            sender="decision_maker_2",
            receiver="voting_coordinator",
            message="投票：B > C > A",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "voter": "decision_maker_2",
                "vote_choice": ["方案B", "方案C", "方案A"]
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE",
            sender="decision_maker_3",
            receiver="voting_coordinator",
            message="投票：C > B > A",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "voter": "decision_maker_3",
                "vote_choice": ["方案C", "方案B", "方案A"]
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="COMPETITION_RESULT",
            sender="orchestrator",
            receiver="all_participants",
            message="最终选择：方案C胜出（偏好投票：C获得2票第一选择）",
            metadata={
                "competition_id": "DESIGN-2024-001",
                "winner": "方案C",
                "solution_name": "云托管方案",
                "voting_breakdown": {
                    "方案C": {"first_choice": 2, "total_points": 5},
                    "方案B": {"first_choice": 1, "total_points": 4},
                    "方案A": {"first_choice": 0, "total_points": 0}
                },
                "next_steps": ["联系云厂商", "架构评审", "开始实施"]
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="WORKFLOW_COMPLETE",
            sender="orchestrator",
            receiver="system",
            message="方案设计竞争博弈流程完成",
            metadata={
                "total_designers": 3,
                "total_reviewers": 1,
                "total_voters": 3,
                "winner": "方案C",
                "winner_score": 85,
                "final_status": "success"
            }
        ))
        
        return events
    
    def _simulate_generic(self, scenario: Dict[str, Any], start_ts: int) -> List[ExecutionEvent]:
        """通用竞争模拟"""
        ts = start_ts
        events = []
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="COMPETITION_START",
            sender="orchestrator",
            receiver="all_competitors",
            message="竞争开始",
            metadata={"competition_id": "COMP-001"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="SUBMISSION",
            sender="competitor_1",
            receiver="orchestrator",
            message="竞争者1提交结果",
            metadata={"submitter": "competitor_1"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="SUBMISSION",
            sender="competitor_2",
            receiver="orchestrator",
            message="竞争者2提交结果",
            metadata={"submitter": "competitor_2"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="SUBMISSION",
            sender="competitor_3",
            receiver="orchestrator",
            message="竞争者3提交结果",
            metadata={"submitter": "competitor_3"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="EVALUATION_REQUEST",
            sender="orchestrator",
            receiver="evaluator",
            message="请求评估",
            metadata={"submissions_count": 3}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="EVALUATION_RESULT",
            sender="evaluator",
            receiver="orchestrator",
            message="评估完成",
            metadata={
                "scores": {"competitor_1": 85, "competitor_2": 90, "competitor_3": 80}
            }
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE_REQUEST",
            sender="voting_coordinator",
            receiver="voters",
            message="请求投票",
            metadata={"candidates": ["competitor_1", "competitor_2", "competitor_3"]}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE",
            sender="voter_1",
            receiver="voting_coordinator",
            message="投票给竞争者2",
            metadata={"vote_choice": "competitor_2"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="VOTE",
            sender="voter_2",
            receiver="voting_coordinator",
            message="投票给竞争者2",
            metadata={"vote_choice": "competitor_2"}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="COMPETITION_RESULT",
            sender="orchestrator",
            receiver="all_participants",
            message="结果：竞争者2胜出",
            metadata={"winner": "competitor_2", "votes": 2}
        ))
        ts += 1
        
        events.append(ExecutionEvent(
            timestamp=ts,
            event_type="WORKFLOW_COMPLETE",
            sender="orchestrator",
            receiver="system",
            message="竞争流程完成",
            metadata={"winner": "competitor_2", "final_status": "success"}
        ))
        
        return events
    
    def _get_task_tree_description(self) -> str:
        return """竞争博弈模式的任务树特点：
- 根节点：协调器负责竞争流程管理
- 竞争者节点：多个独立的竞争者并行完成相同任务
- 评估节点：对所有竞争者结果进行独立评估
- 投票节点：基于评估结果进行投票决策
- 仲裁节点：处理平局或争议情况
- 特点：竞争者之间独立工作，互不干扰"""
    
    def _get_agent_roles(self) -> List[Dict[str, str]]:
        return [
            {"role": "orchestrator", "description": "竞争流程协调器"},
            {"role": "market_analyst", "description": "市场分析师"},
            {"role": "tech_analyst", "description": "技术分析师"},
            {"role": "business_analyst", "description": "商业分析师"},
            {"role": "designer_a", "description": "设计师A"},
            {"role": "designer_b", "description": "设计师B"},
            {"role": "designer_c", "description": "设计师C"},
            {"role": "evaluator", "description": "评估员"},
            {"role": "review_panel", "description": "评审团"},
            {"role": "voting_coordinator", "description": "投票协调者"},
            {"role": "voter", "description": "投票者"},
            {"role": "arbitrator", "description": "仲裁者"},
            {"role": "decision_maker", "description": "决策者"}
        ]
    
    def _generate_summary(self, scenario: Dict[str, Any], events: List[ExecutionEvent]) -> str:
        scenario_name = scenario.get("name", "unknown")
        
        submissions = sum(1 for e in events if e.event_type == "SUBMISSION")
        evaluations = sum(1 for e in events if e.event_type == "EVALUATION_RESULT")
        votes = sum(1 for e in events if e.event_type == "VOTE")
        
        winner_events = [e for e in events if e.event_type == "COMPETITION_RESULT"]
        winner = winner_events[0].metadata.get("winner", "N/A") if winner_events else "N/A"
        
        return f"""【竞争博弈模式执行摘要】

场景名称: {scenario_name}
场景描述: {scenario.get('description', 'N/A')}

执行统计:
- 总事件数: {len(events)}
- 竞争者提交数: {submissions}
- 评估次数: {evaluations}
- 投票次数: {votes}
- 最终胜出者: {winner}

竞争特点:
- 独立评估，互不干扰
- 多维度对比评分
- 投票或仲裁决策
- 透明公正的流程

适用场景建议:
- 需要多角度评估的创意筛选
- 多个方案竞争性对比选择
- 需要集体决策的投资评估
- 存在争议需要仲裁的场景"""
