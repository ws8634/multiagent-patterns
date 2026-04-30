"""
内置场景定义
"""
from typing import Dict, Any
from .models import ModeType, Scenario


BUILTIN_SCENARIOS: Dict[str, Dict[str, Any]] = {
    "cooperation": {
        "web_development": {
            "name": "web_development",
            "description": "团队协作开发一个Web应用",
            "mode": "cooperation",
            "business_context": "一个互联网公司需要快速开发一个电商Web应用，包括前端界面、后端API和数据库设计",
            "goals": [
                "完成前端用户界面开发",
                "实现后端RESTful API",
                "设计并实现数据库",
                "完成集成测试"
            ],
            "constraints": [
                "3周内完成",
                "技术栈：React + Flask + PostgreSQL",
                "代码必须有单元测试覆盖"
            ]
        },
        "document_analysis": {
            "name": "document_analysis",
            "description": "多模块协作分析大型文档",
            "mode": "cooperation",
            "business_context": "法律团队需要分析一份复杂的合同文档，提取关键条款、风险点和建议",
            "goals": [
                "提取合同关键信息提取",
                "风险条款识别",
                "法律合规性检查",
                "生成摘要报告"
            ],
            "constraints": [
                "24小时内完成",
                "保持原始文档格式",
                "结果需要人工复核"
            ]
        }
    },
    "hierarchy": {
        "project_management": {
            "name": "project_management",
            "description": "层级式项目管理与任务分配",
            "mode": "hierarchy",
            "business_context": "大型软件项目需要从CEO到执行层的层级式管理",
            "goals": [
                "制定项目整体规划",
                "任务分解与分配",
                "进度监控与汇报",
                "问题升级与决策"
            ],
            "constraints": [
                "严格遵循组织架构",
                "逐级上报机制",
                "每周进度报告"
            ]
        },
        "customer_support": {
            "name": "customer_support",
            "description": "客服工单层级处理系统",
            "mode": "hierarchy",
            "business_context": "客户服务中心需要处理不同复杂度的工单，通过层级升级机制",
            "goals": [
                "快速响应客户问题",
                "按复杂度分配处理",
                "复杂问题升级",
                "客户满意度跟踪"
            ],
            "constraints": [
                "SLA响应时间要求",
                "知识库支持",
                "工单闭环管理"
            ]
        }
    },
    "competition": {
        "idea_evaluation": {
            "name": "idea_evaluation",
            "description": "多方专家对产品创意进行竞争性评估",
            "mode": "competition",
            "business_context": "公司需要从多个产品创意中选择最优方案，通过多专家竞争性评估",
            "goals": [
                "多角度评估创意",
                "识别优劣势对比",
                "竞争性投票决策",
                "形成最终建议"
            ],
            "constraints": [
                "独立评估原则",
                "匿名投票机制",
                "少数服从多数"
            ]
        },
        "solution_design": {
            "name": "solution_design",
            "description": "多个设计方案竞争性对比选择",
            "mode": "competition",
            "business_context": "技术团队需要为一个复杂问题设计多种方案，通过竞争性对比选择最优",
            "goals": [
                "多种方案设计",
                "方案可行性分析",
                "方案对比评分",
                "选定最终方案"
            ],
            "constraints": [
                "独立设计原则",
                "客观评分标准",
                "专家评审机制"
            ]
        }
    }
}


def get_builtin_scenario(mode: str, scenario_name: str) -> Dict[str, Any]:
    """获取内置场景"""
    mode_scenarios = BUILTIN_SCENARIOS.get(mode, {})
    scenario = mode_scenarios.get(scenario_name)
    if scenario is None:
        raise ValueError(f"未找到模式 '{mode}' 下的场景 '{scenario_name}'")
    return scenario


def list_builtin_scenarios(mode: str = None) -> Dict[str, Any]:
    """列出所有内置场景"""
    if mode:
        return BUILTIN_SCENARIOS.get(mode, {})
    return BUILTIN_SCENARIOS


def validate_scenario(scenario_data: Dict[str, Any]) -> Dict[str, str]:
    """验证场景数据是否完整"""
    required_fields = ["name", "description", "mode"]
    missing = []
    for field in required_fields:
        if field not in scenario_data or not scenario_data[field]:
            missing.append(field)
    return {"valid": len(missing) == 0, "missing_fields": missing}
