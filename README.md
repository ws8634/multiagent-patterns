# 多 Agent 协同模式

可运行、可验证的多Agent协同模式参考实现 - 分工协作、层级管控、竞争博弈三种模式的任务拆分、通信方案和模拟执行。

## 快速开始

本项目使用Python标准库实现，无需额外安装第三方依赖。

### 运行分工协作模式
```bash
python -m mamodes --mode cooperation --scenario web_development --out cooperation_result.json
```

### 运行层级管控模式
```bash
python -m mamodes --mode hierarchy --scenario customer_support --out hierarchy_result.json
```

### 运行竞争博弈模式
```bash
python -m mamodes --mode competition --scenario idea_evaluation --out competition_result.json
```

### 运行测试
```bash
python -m unittest discover tests/ -v
```

## 项目简介

本项目提供了三种多Agent协同模式的可运行参考实现：

| 模式 | 英文 | 适用场景 |
|------|------|----------|
| 分工协作 | cooperation | 需要多领域专业知识的复杂任务，可拆分为独立子任务 |
| 层级管控 | hierarchy | 需要逐级决策、问题升级处理的场景 |
| 竞争博弈 | competition | 需要多角度评估、投票决策的场景 |

每种模式都包含：
- **适用场景说明** - 该模式适合什么业务场景
- **任务拆分方案** - 任务树结构、子任务依赖关系、输入输出契约
- **通信方案** - 消息类型定义、时序流程、重试策略、降级路径
- **模拟执行** - 模拟多Agent对话与调度过程的日志输出

## 命令行参数

```bash
python -m mamodes [OPTIONS]

选项:
  -m, --mode MODE          协同模式: cooperation | hierarchy | competition (必需)
  -s, --scenario NAME      内置场景名称
  -f, --scenario-file FILE 从文件加载场景 (支持JSON或纯文本)
  -o, --out FILE           JSON输出文件路径
  -l, --list-scenarios     列出所有可用的内置场景
  -v, --version            显示版本号
  -h, --help               显示帮助信息
```

## 场景输入格式

### 内置场景列表

| 模式 | 场景名称 | 描述 |
|------|----------|------|
| cooperation | web_development | 团队协作开发Web应用 |
| cooperation | document_analysis | 多模块协作分析大型文档 |
| hierarchy | project_management | 层级式项目管理 |
| hierarchy | customer_support | 客服工单层级处理 |
| competition | idea_evaluation | 产品创意竞争性评估 |
| competition | solution_design | 多个方案竞争性对比选择 |

### 自定义场景文件格式 (JSON)

```json
{
  "name": "my_custom_scenario",
  "description": "我的自定义场景描述",
  "mode": "cooperation",
  "business_context": "具体业务背景描述",
  "goals": ["目标1", "目标2"],
  "constraints": ["约束条件1", "约束条件2"]
}
```

### 必需字段

| 字段 | 类型 | 说明 |
|------|------|------|
| name | string | 场景名称 |
| description | string | 场景描述 |
| mode | string | 模式类型: cooperation | hierarchy | competition |

### 纯文本场景文件

如果传入的是纯文本文件（非JSON格式），程序会自动将其包装为场景对象：
- name: 文件名
- description: 文件内容前500字符
- mode: 默认为 cooperation

## 输出结构说明

### 标准输出 (stdout) 报告

报告包含以下五个部分：

1. **【一、适用场景】** - 该模式适用的典型业务场景及特点
2. **【二、任务拆分方案】**
   - 任务树结构（树形可视化）
   - 子任务依赖关系与执行顺序
   - 输入输出契约示例
3. **【三、通信方案】**
   - 消息类型定义（字段、类型、是否必需）
   - 时序流程图
   - 重试策略
   - 失败与降级路径
4. **【四、模拟执行日志】**
   - 事件流时序输出
   - 参与角色说明
5. **【五、执行摘要】**
   - 执行统计数据
   - 模式特点总结
   - 适用场景建议

### JSON 导出文件结构

```json
{
  "mode": "cooperation",
  "scenario_name": "web_development",
  "applicable_scenarios": [
    {
      "name": "Web应用开发",
      "description": "前端、后端、数据库、测试等多角色协作开发",
      "key_characteristics": "角色专业化、任务并行、结果整合"
    }
  ],
  "task_tree": {
    "root": {
      "id": "web_project",
      "name": "Web应用开发项目",
      "agent_role": "orchestrator",
      "dependencies": [],
      "io_contract": {
        "inputs": {},
        "outputs": {}
      },
      "sub_tasks": []
    },
    "description": "任务树描述"
  },
  "communication_protocol": {
    "message_types": [],
    "sequence_diagram": [],
    "retry_policy": {},
    "fallback_paths": []
  },
  "simulation": {
    "events": [
      {
        "timestamp": 1,
        "event_type": "TASK_ASSIGN",
        "sender": "orchestrator",
        "receiver": "database_engineer",
        "message": "分配数据库设计任务",
        "metadata": {}
      }
    ],
    "agent_roles": [],
    "total_steps": 16
  },
  "final_summary": "执行摘要文本"
}
```

## 常见错误与排查

### 错误1: 无效的模式

**错误信息:**
```
error: argument --mode/-m: invalid choice: 'invalid_mode' (choose from cooperation, hierarchy, competition)
```

**原因:** 指定的 `--mode` 参数值不在有效列表中。

**解决方法:** 确认模式参数为以下三个值之一：
- `cooperation` - 分工协作模式
- `hierarchy` - 层级管控模式
- `competition` - 竞争博弈模式

### 错误2: 场景文件不存在

**错误信息:**
```
错误: 场景文件不存在: '/path/to/nonexistent.json'
```

**原因:** 指定的 `--scenario-file` 路径不存在。

**解决方法:**
- 确认文件路径正确
- 使用绝对路径或相对于当前工作目录的路径
- 使用 `--list-scenarios` 查看内置场景

### 错误3: JSON解析错误

**错误信息:**
```
错误: JSON解析错误: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```

**原因:** 场景文件不是有效的JSON格式。

**解决方法:**
- 检查JSON格式是否正确（使用双引号而非单引号）
- 对于非JSON格式的纯文本，程序会自动处理，建议确保文件扩展名不是 `.json`

### 错误4: 场景数据缺少必需字段

**错误信息:**
```
错误: 场景数据缺少必需字段: description, mode
```

**原因:** JSON场景文件缺少必需的字段。

**解决方法:** 确保JSON文件包含以下必需字段：
```json
{
  "name": "场景名称",
  "description": "场景描述",
  "mode": "cooperation|hierarchy|competition"
}
```

## 目录结构

```
.
├── mamodes/                    # 主包目录
│   ├── __init__.py            # 包初始化
│   ├── __main__.py            # 命令行入口
│   ├── cli.py                 # CLI逻辑
│   ├── models.py              # 数据模型定义
│   ├── scenarios.py           # 内置场景定义
│   ├── reporter.py            # 报告生成器
│   └── patterns/              # 模式实现
│       ├── __init__.py
│       ├── base.py            # 模式基类
│       ├── cooperation.py     # 分工协作模式
│       ├── hierarchy.py       # 层级管控模式
│       └── competition.py     # 竞争博弈模式
├── tests/                     # 测试目录
│   ├── __init__.py
│   └── test_cli.py            # 单元测试
└── README.md                  # 本文档
```

## 依赖说明

本项目仅使用Python标准库，无需安装任何第三方依赖。

- Python版本: 3.8+
- 标准库模块: `argparse`, `json`, `dataclasses`, `enum`, `unittest` 等

## 输出稳定性保证

本项目的输出具有以下特性：

1. **确定性输出**: 相同输入多次运行产生相同输出
2. **无随机数或时间戳**: 报告内容稳定可比对
3. **JSON与报告内容一致**: stdout报告与导出的JSON包含相同信息

## 验收命令

**唯一验收命令（等价于make test）：**
```bash
python -m unittest discover tests/ -v
```

## 验证验收

执行以下命令验证项目功能：

```bash
# 1. 运行分工协作模式并生成JSON
python -m mamodes --mode cooperation --scenario web_development --out test_coop.json

# 2. 分别运行三种模式
python -m mamodes --mode cooperation --scenario document_analysis
python -m mamodes --mode hierarchy --scenario project_management
python -m mamodes --mode competition --scenario solution_design

# 3. 测试非法模式 (应报错并以非0退出)
python -m mamodes --mode invalid_mode 2>&1; echo "Exit code: $?"

# 4. 测试损坏的场景文件 (应报错并以非0退出)
echo '{invalid json' > /tmp/bad.json
python -m mamodes --mode cooperation --scenario-file /tmp/bad.json 2>&1; echo "Exit code: $?"

# 5. 运行所有测试
python -m unittest discover tests/ -v
```

## 版本历史

- 1.0.0 - 初始版本，支持三种模式、场景文件加载、报告生成、JSON导出
