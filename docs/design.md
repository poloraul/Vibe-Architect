# Vibe Architect 系统设计文档

> 版本：v1.0
> 日期：2026-05-07
> 状态：草案

---

## 1. 项目概述

### 1.1 项目定位

Vibe Architect 是一款面向企业架构团队的 CLI 工具，通过大模型能力将业务需求转化为完整、可落地的技术方案。

### 1.2 核心价值

- **需求结构化**：通过渐进式对话，将模糊需求转化为清晰、完整的需求规格
- **方案可追溯**：每个技术决策都有推理过程和依据
- **输出标准化**：生成包含多视角架构的标准技术方案文档

### 1.3 目标用户

- 企业架构团队
- 资深技术架构师
- 具备深厚技术背景，需要高质量方案输出

---

## 2. 系统架构

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                      CLI Interface                          │
│                   (命令解析 / 交互渲染)                       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Conversation Engine                       │
│                (对话管理 / 状态机 / 意图识别)                  │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│ Requirement      │ │ Solution         │ │ Output           │
│ Analyzer         │ │ Generator        │ │ Formatter        │
│ 需求分析器        │ │ 方案生成器        │ │ 输出格式化        │
└──────────────────┘ └──────────────────┘ └──────────────────┘
              │               │               │
              └───────────────┼───────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     LLM Provider Layer                      │
│              (多模型适配 / 统一接口 / 流式响应)                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      Storage Layer                          │
│          (历史记录 / 配置管理 / 模板缓存)                      │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 架构分层说明

| 层级 | 职责 | 关键组件 |
|------|------|----------|
| 表现层 | 用户交互、命令解析、输出渲染 | CLI Interface |
| 业务层 | 对话流程、需求分析、方案生成 | Conversation Engine, Analyzer, Generator |
| 服务层 | 大模型调用、统一适配 | LLM Provider Layer |
| 数据层 | 持久化存储、配置管理 | Storage Layer |

---

## 3. 模块划分

### 3.1 模块总览

```
vibe-architect/
├── cli/                    # CLI 入口与命令
├── engine/                 # 核心引擎
│   ├── conversation/       # 对话管理
│   ├── requirement/        # 需求分析
│   └── solution/           # 方案生成
├── provider/               # LLM 提供商适配
├── storage/                # 存储管理
├── templates/              # 提示词模板
└── utils/                  # 工具函数
```

### 3.2 核心模块详细设计

#### 3.2.1 CLI Module (cli/)

**职责**：处理命令行输入，渲染交互界面

| 组件 | 功能 |
|------|------|
| `app.py` | CLI 入口，命令路由 |
| `commands/` | 各子命令实现（new、history、config 等） |
| `ui/` | 交互式 UI 渲染（进度条、表格、高亮） |

**关键命令**：
```
vibe new          # 开始新的需求对话
vibe continue <id> # 继续已有对话
vibe history      # 查看历史方案
vibe config       # 配置模型 API Key
vibe export <id>  # 导出指定方案
```

#### 3.2.2 Conversation Engine (engine/conversation/)

**职责**：管理对话生命周期，维护对话状态

| 组件 | 功能 |
|------|------|
| `manager.py` | 对话创建、恢复、结束 |
| `state_machine.py` | 对话状态机（见 3.2.2.1） |
| `context.py` | 对话上下文管理 |
| `intent.py` | 用户意图识别 |

**3.2.2.1 对话状态机**

```
┌─────────┐    用户输入     ┌──────────┐
│  INIT   │ ──────────────▶│ GATHERING │
└─────────┘                └──────────┘
                                │
                    ┌───────────┼───────────┐
                    ▼           ▼           ▼
              ┌──────────┐ ┌──────────┐ ┌──────────┐
              │ CLARIFY  │ │ CONFIRM  │ │ ANALYZE  │
              │  澄清    │ │  确认    │ │  分析    │
              └──────────┘ └──────────┘ └──────────┘
                    │           │           │
                    └───────────┼───────────┘
                                ▼
                         ┌──────────┐
                         │ COMPLETE │
                         │  完成    │
                         └──────────┘
                                │
                                ▼
                         ┌──────────┐
                         │ GENERATE │
                         │ 方案生成  │
                         └──────────┘
                                │
                                ▼
                         ┌──────────┐
                         │  OUTPUT  │
                         │  输出    │
                         └──────────┘
```

**状态说明**：

| 状态 | 触发条件 | 行为 |
|------|----------|------|
| INIT | 启动新对话 | 初始化上下文，展示欢迎信息 |
| GATHERING | 用户输入需求 | 收集需求信息，提取关键点 |
| CLARIFY | 需求存在模糊点 | 系统生成澄清问题 |
| CONFIRM | 信息收集完成 | 展示需求摘要，请求用户确认 |
| ANALYZE | 用户确认需求 | 深度分析需求完整度 |
| COMPLETE | 需求满足完成标准 | 标记需求收集结束 |
| GENERATE | 进入生成阶段 | 调用方案生成器 |
| OUTPUT | 方案生成完成 | 格式化输出 Markdown 文档 |

**3.2.2.2 需求完成标准**

需求收集阶段结束需满足以下条件：

1. **用户确认**：用户明确表示需求已完整
2. **系统判断**（需同时满足）：
   - 核心要素覆盖：业务目标、用户群体、核心功能、性能要求、技术约束
   - 模糊度低于阈值：无未解决的澄清问题
   - 信息密度达标：关键信息点数量 ≥ N（可配置）

#### 3.2.3 Requirement Analyzer (engine/requirement/)

**职责**：解析、结构化、验证需求

| 组件 | 功能 |
|------|------|
| `parser.py` | 从对话中提取需求信息 |
| `validator.py` | 验证需求完整性、一致性 |
| `structurer.py` | 将需求结构化为标准模型 |
| `questions.py` | 生成澄清问题 |

**需求信息提取维度**：

| 维度 | 提取内容 | 示例问题 |
|------|----------|----------|
| 业务目标 | 系统要解决的核心问题 | "系统的核心业务价值是什么？" |
| 用户群体 | 目标用户及其特征 | "主要用户是谁？有多少用户？" |
| 功能范围 | 核心功能、边界功能 | "必须有哪些功能？哪些是可选的？" |
| 非功能需求 | 性能、可用性、可扩展性 | "预期的 QPS 是多少？SLA 要求？" |
| 技术约束 | 技术栈限制、集成要求 | "有必须使用的技术栈吗？需要对接哪些系统？" |
| 资源约束 | 团队规模、时间线、预算 | "团队有多少人？预期上线时间？" |

#### 3.2.4 Solution Generator (engine/solution/)

**职责**：基于需求生成完整技术方案

| 组件 | 功能 |
|------|------|
| `orchestrator.py` | 协调各章节生成顺序 |
| `overall.py` | 整体架构生成 |
| `business.py` | 业务架构生成 |
| `technical.py` | 技术架构生成 |
| `data.py` | 数据架构生成 |
| `security.py` | 安全架构生成 |
| `deployment.py` | 部署架构生成 |
| `planning.py` | 项目计划生成 |
| `mermaid.py` | Mermaid 图表生成 |

**方案章节生成顺序**：

```
整体架构 ──▶ 业务架构 ──▶ 技术架构 ──▶ 数据架构
                                            │
                                            ▼
                  项目计划 ◀── 部署架构 ◀── 安全架构
```

各章节依赖关系：
- 整体架构：无依赖，首先生成
- 业务架构：依赖整体架构
- 技术架构：依赖业务架构
- 数据架构：依赖业务架构、技术架构
- 安全架构：依赖技术架构
- 部署架构：依赖技术架构、数据架构
- 项目计划：依赖所有架构章节

#### 3.2.5 LLM Provider (provider/)

**职责**：统一大模型调用接口，支持多模型切换

| 组件 | 功能 |
|------|------|
| `base.py` | 抽象基类，定义统一接口 |
| `openai.py` | OpenAI 模型适配 |
| `anthropic.py` | Claude 模型适配 |
| `openrouter.py` | OpenRouter 适配（支持多模型） |
| `factory.py` | 模型实例工厂 |
| `config.py` | API Key 配置管理 |

**统一接口设计**：

```python
class BaseProvider(ABC):
    @abstractmethod
    async def chat(
        self,
        messages: List[Message],
        model: str,
        temperature: float = 0.7,
        stream: bool = True
    ) -> AsyncIterator[str]:
        """流式对话接口"""
        pass

    @abstractmethod
    def list_models(self) -> List[str]:
        """列出可用模型"""
        pass
```

**配置结构**：

```yaml
providers:
  openai:
    api_key: "sk-xxx"
    default_model: "gpt-4"
  anthropic:
    api_key: "sk-ant-xxx"
    default_model: "claude-sonnet-4-6"
  openrouter:
    api_key: "sk-or-xxx"
    default_model: "auto"
```

#### 3.2.6 Storage Module (storage/)

**职责**：本地数据持久化

| 组件 | 功能 |
|------|------|
| `conversation_store.py` | 对话历史存储 |
| `solution_store.py` | 方案文档存储 |
| `config_store.py` | 配置信息存储 |
| `cache.py` | 临时缓存（如流式响应中断恢复） |

**存储目录结构**：

```
~/.vibe-architect/
├── config.yaml           # 全局配置
├── conversations/        # 对话历史
│   ├── conv-20260507-001.json
│   └── conv-20260507-002.json
├── solutions/            # 生成的方案
│   ├── sol-20260507-001/
│   │   ├── solution.md   # 方案文档
│   │   └── metadata.json # 元数据
│   └── sol-20260507-002/
└── cache/                # 临时缓存
```

#### 3.2.7 Templates Module (templates/)

**职责**：提示词模板管理

| 组件 | 功能 |
|------|------|
| `system_prompts.yaml` | 系统角色提示词 |
| `requirement_prompts.yaml` | 需求分析相关提示词 |
| `architecture_prompts.yaml` | 架构设计相关提示词 |
| `questions_prompts.yaml` | 澄清问题生成提示词 |

---

## 4. 数据结构

### 4.1 核心数据模型

#### 4.1.1 Conversation (对话)

```python
@dataclass
class Conversation:
    id: str                    # 唯一标识
    created_at: datetime       # 创建时间
    updated_at: datetime       # 更新时间
    status: ConversationStatus # 状态
    messages: List[Message]    # 消息列表
    context: ConversationContext # 上下文
    requirement: Optional[Requirement] # 结构化需求
    solution: Optional[Solution] # 生成的方案

class ConversationStatus(Enum):
    INIT = "init"
    GATHERING = "gathering"
    CLARIFYING = "clarifying"
    CONFIRMING = "confirming"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    GENERATING = "generating"
    OUTPUT = "output"
```

#### 4.1.2 Message (消息)

```python
@dataclass
class Message:
    id: str
    role: Role                 # user / assistant / system
    content: str               # 消息内容
    created_at: datetime
    metadata: dict             # 扩展信息（如意图、实体）

class Role(Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
```

#### 4.1.3 Requirement (需求)

```python
@dataclass
class Requirement:
    """结构化需求模型"""

    # 基本信息
    project_name: str
    project_type: ProjectType  # NEW / UPGRADE / REFACTOR / OPTIMIZE
    description: str           # 项目描述

    # 业务维度
    business_goals: List[str]      # 业务目标
    target_users: List[UserGroup]  # 目标用户群体
    core_features: List[Feature]   # 核心功能

    # 非功能需求
    performance: PerformanceReq    # 性能要求
    availability: float            # 可用性要求 (如 99.9%)
    scalability: ScalabilityReq    # 可扩展性要求

    # 约束
    tech_constraints: List[str]    # 技术约束
    integrations: List[str]        # 需集成的系统
    team_info: TeamInfo            # 团队信息
    timeline: Timeline             # 时间线

    # 验证信息
    completeness_score: float      # 完整度评分 (0-1)
    clarity_score: float           # 清晰度评分 (0-1)
    pending_questions: List[str]   # 待澄清问题

class ProjectType(Enum):
    NEW = "new"              # 全新系统
    UPGRADE = "upgrade"      # 系统升级
    REFACTOR = "refactor"    # 系统重构
    OPTIMIZE = "optimize"    # 性能优化

@dataclass
class UserGroup:
    name: str              # 用户群体名称
    description: str       # 描述
    scale: str             # 规模 (如 "1000+ 活跃用户")
    characteristics: List[str]  # 特征

@dataclass
class Feature:
    name: str
    description: str
    priority: Priority     # MUST / SHOULD / NICE
    dependencies: List[str]  # 依赖的其他功能

class Priority(Enum):
    MUST = "must"
    SHOULD = "should"
    NICE = "nice"

@dataclass
class PerformanceReq:
    expected_qps: Optional[int]
    latency_target: Optional[str]   # 如 "< 100ms P99"
    data_volume: Optional[str]       # 如 "10TB"
```

#### 4.1.4 Solution (方案)

```python
@dataclass
class Solution:
    """技术方案模型"""

    id: str
    conversation_id: str
    created_at: datetime

    # 方案章节
    overall_architecture: OverallArchitecture    # 整体架构
    business_architecture: BusinessArchitecture  # 业务架构
    technical_architecture: TechnicalArchitecture # 技术架构
    data_architecture: DataArchitecture          # 数据架构
    security_architecture: SecurityArchitecture  # 安全架构
    deployment_architecture: DeploymentArchitecture # 部署架构
    project_plan: ProjectPlan                    # 项目计划

    # 元信息
    model_used: str           # 使用的模型
    generation_time: float    # 生成耗时

@dataclass
class OverallArchitecture:
    summary: str                         # 架构概述
    core_decisions: List[ArchitectureDecision]  # 核心决策
    architecture_style: str              # 架构风格 (微服务/单体/Serverless等)
    diagram: MermaidDiagram              # 架构图

@dataclass
class ArchitectureDecision:
    title: str
    decision: str          # 决策内容
    rationale: str         # 决策理由
    alternatives: List[str]  # 备选方案
    trade_offs: str        # 权衡分析

@dataclass
class BusinessArchitecture:
    business_domains: List[BusinessDomain]  # 业务领域
    business_processes: List[BusinessProcess]  # 业务流程
    capabilities: List[BusinessCapability]  # 业务能力
    diagram: MermaidDiagram

@dataclass
class TechnicalArchitecture:
    system_components: List[SystemComponent]  # 系统组件
    interactions: List[ComponentInteraction]  # 组件交互
    tech_stack: TechStack                     # 技术栈
    diagram: MermaidDiagram

@dataclass
class DataArchitecture:
    data_models: List[DataModel]       # 数据模型
    data_flow: List[DataFlow]          # 数据流向
    storage_strategy: StorageStrategy  # 存储策略
    diagram: MermaidDiagram

@dataclass
class SecurityArchitecture:
    security_layers: List[SecurityLayer]  # 安全层级
    auth_mechanism: str                    # 认证机制
    data_protection: str                   # 数据保护策略
    compliance: List[str]                  # 合规要求

@dataclass
class DeploymentArchitecture:
    infrastructure: str              # 基础设施
    deployment_strategy: str         # 部署策略
    ci_cd: str                       # CI/CD 方案
    monitoring: MonitoringStrategy   # 监控方案
    diagram: MermaidDiagram

@dataclass
class ProjectPlan:
    phases: List[ProjectPhase]  # 项目阶段
    milestones: List[Milestone] # 里程碑
    risks: List[Risk]           # 风险项
    resource_estimate: str      # 资源估算

@dataclass
class MermaidDiagram:
    diagram_type: str       # flowchart / sequenceDiagram / classDiagram 等
    content: str            # Mermaid 源码
    description: str        # 图表描述
```

---

## 5. 核心流程

### 5.1 主流程时序图

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant ConversationEngine
    participant RequirementAnalyzer
    participant SolutionGenerator
    participant LLMProvider
    participant Storage

    User->>CLI: vibe new
    CLI->>ConversationEngine: create_conversation()
    ConversationEngine->>Storage: save_conversation()
    ConversationEngine-->>CLI: conversation_id

    loop 需求收集阶段
        User->>CLI: 输入需求描述
        CLI->>ConversationEngine: add_message(content)
        ConversationEngine->>LLMProvider: chat(messages)
        LLMProvider-->>ConversationEngine: 响应流
        ConversationEngine->>RequirementAnalyzer: extract_info(content)
        RequirementAnalyzer-->>ConversationEngine: 提取的信息

        alt 需要澄清
            ConversationEngine->>LLMProvider: generate_questions(context)
            LLMProvider-->>ConversationEngine: 澄清问题
            ConversationEngine-->>CLI: 展示问题
        end

        ConversationEngine->>RequirementAnalyzer: check_completeness()
        RequirementAnalyzer-->>ConversationEngine: 完整度评估
    end

    Note over User,Storage: 用户确认需求完整

    ConversationEngine->>RequirementAnalyzer: structure_requirement()
    RequirementAnalyzer-->>ConversationEngine: Requirement 对象

    Note over ConversationEngine,Storage: 进入方案生成阶段

    loop 各章节生成
        ConversationEngine->>SolutionGenerator: generate_chapter(chapter_type)
        SolutionGenerator->>LLMProvider: chat(chapter_prompt)
        LLMProvider-->>SolutionGenerator: 章节内容
        SolutionGenerator-->>ConversationEngine: Chapter 对象
    end

    ConversationEngine->>Storage: save_solution()
    ConversationEngine-->>CLI: 方案生成完成
    CLI-->>User: 输出 Markdown 文件路径
```

### 5.2 需求澄清流程

```mermaid
flowchart TD
    A[用户输入需求] --> B{需求解析}
    B --> C[提取关键信息]
    C --> D{完整度检查}

    D -->|完整度不足| E[识别缺失维度]
    E --> F[生成澄清问题]
    F --> G[展示问题给用户]
    G --> H[用户回答]
    H --> B

    D -->|完整度达标| I{模糊度检查}
    I -->|存在模糊点| J[生成针对性问题]
    J --> G

    I -->|无模糊点| K[生成需求摘要]
    K --> L[展示摘要确认]
    L --> M{用户确认}

    M -->|确认| N[需求收集完成]
    M -->|修改| O[用户提供补充信息]
    O --> B
```

### 5.3 方案生成流程

```mermaid
flowchart TD
    A[开始生成方案] --> B[生成整体架构]
    B --> C[生成业务架构]
    C --> D[生成技术架构]
    D --> E[生成数据架构]
    E --> F[生成安全架构]
    F --> G[生成部署架构]
    G --> H[生成项目计划]

    B --> I[生成 Mermaid 图表]
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I

    H --> J[组装完整文档]
    I --> J
    J --> K[保存 Markdown 文件]
    K --> L[输出完成]
```

---

## 6. 技术选型

### 6.1 技术栈建议

| 层级 | 技术选型 | 理由 |
|------|----------|------|
| 编程语言 | Python 3.11+ | AI 生态成熟、开发效率高 |
| CLI 框架 | Typer + Rich | 现代化 CLI、丰富的渲染能力 |
| 异步框架 | asyncio + aiohttp | 支持流式响应、并发调用 |
| 配置管理 | Pydantic + YAML | 类型安全、配置灵活 |
| 存储方案 | SQLite + JSON 文件 | 轻量级、无需额外依赖 |
| 测试框架 | pytest + pytest-asyncio | 异步测试支持 |

### 6.2 依赖清单

```
# 核心依赖
typer>=0.9.0           # CLI 框架
rich>=13.0.0           # 终端渲染
pydantic>=2.0.0        # 数据验证
pyyaml>=6.0            # YAML 解析
aiohttp>=3.9.0         # 异步 HTTP

# LLM SDK
openai>=1.0.0          # OpenAI SDK
anthropic>=0.18.0      # Anthropic SDK

# 工具库
python-dotenv>=1.0.0   # 环境变量
aiosqlite>=0.19.0      # 异步 SQLite
```

---

## 7. 项目结构

```
vibe-architect/
├── pyproject.toml           # 项目配置
├── README.md
├── .env.example             # 环境变量示例
│
├── src/
│   └── vibe_architect/
│       ├── __init__.py
│       ├── __main__.py      # 入口点
│       │
│       ├── cli/             # CLI 模块
│       │   ├── __init__.py
│       │   ├── app.py
│       │   ├── commands/
│       │   │   ├── __init__.py
│       │   │   ├── new.py
│       │   │   ├── history.py
│       │   │   ├── config.py
│       │   │   └── export.py
│       │   └── ui/
│       │       ├── __init__.py
│       │       ├── console.py
│       │       └── renderers.py
│       │
│       ├── engine/          # 核心引擎
│       │   ├── __init__.py
│       │   ├── conversation/
│       │   │   ├── __init__.py
│       │   │   ├── manager.py
│       │   │   ├── state_machine.py
│       │   │   ├── context.py
│       │   │   └── intent.py
│       │   ├── requirement/
│       │   │   ├── __init__.py
│       │   │   ├── parser.py
│       │   │   ├── validator.py
│       │   │   ├── structurer.py
│       │   │   └── questions.py
│       │   └── solution/
│       │       ├── __init__.py
│       │       ├── orchestrator.py
│       │       ├── overall.py
│       │       ├── business.py
│       │       ├── technical.py
│       │       ├── data.py
│       │       ├── security.py
│       │       ├── deployment.py
│       │       ├── planning.py
│       │       └── mermaid.py
│       │
│       ├── provider/        # LLM 提供商
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── openai_provider.py
│       │   ├── anthropic_provider.py
│       │   ├── openrouter_provider.py
│       │   ├── factory.py
│       │   └── config.py
│       │
│       ├── storage/         # 存储
│       │   ├── __init__.py
│       │   ├── conversation_store.py
│       │   ├── solution_store.py
│       │   ├── config_store.py
│       │   └── cache.py
│       │
│       ├── templates/       # 提示词模板
│       │   ├── __init__.py
│       │   ├── system_prompts.yaml
│       │   ├── requirement_prompts.yaml
│       │   ├── architecture_prompts.yaml
│       │   └── questions_prompts.yaml
│       │
│       ├── models/          # 数据模型
│       │   ├── __init__.py
│       │   ├── conversation.py
│       │   ├── message.py
│       │   ├── requirement.py
│       │   └── solution.py
│       │
│       └── utils/           # 工具函数
│           ├── __init__.py
│           ├── logger.py
│           └── helpers.py
│
├── tests/                   # 测试
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_cli/
│   ├── test_engine/
│   ├── test_provider/
│   └── test_storage/
│
└── docs/                    # 文档
    ├── design.md            # 本文档
    ├── user-guide.md
    └── api-reference.md
```

---

## 8. 扩展点设计

### 8.1 支持自定义架构规范（后续版本）

允许企业导入自己的架构规范：
- 技术栈白名单/黑名单
- 架构风格偏好
- 必须包含的检查项
- 自定义输出模板

### 8.2 支持多语言输出（后续版本）

- 支持导出 PDF、Word
- 支持多语言方案输出

### 8.3 集成扩展（后续版本）

- GitHub/GitLab 集成：自动创建 Issue
- Notion/Confluence 集成：同步方案文档
- CI/CD 集成：方案变更触发评审

---

## 9. 风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 大模型输出不稳定 | 方案质量波动 | 多次生成取最优、人工确认关键决策 |
| 需求理解偏差 | 方案不符合预期 | 强化确认环节、可视化需求摘要 |
| 生成耗时过长 | 用户体验差 | 流式输出、进度提示、后台生成 |
| 敏感信息泄露 | 安全风险 | 本地存储、用户自管 API Key |

---

## 10. 里程碑规划

| 阶段 | 目标 | 主要交付物 |
|------|------|------------|
| M1 | 基础框架 | CLI 框架、LLM Provider、基础对话 |
| M2 | 需求收集 | 需求解析、澄清问题、完整性检查 |
| M3 | 方案生成 | 各章节生成、Mermaid 图表 |
| M4 | 完整闭环 | 端到端流程、历史管理、导出功能 |
| M5 | 优化打磨 | 性能优化、错误处理、用户反馈 |

---

## 附录

### A. 示例对话流程

```
User: vibe new

Assistant: 欢迎使用 Vibe Architect！请描述你的项目需求。

User: 我们需要做一个电商系统，支持商品管理、订单管理、支付功能。

Assistant: 收到，这是一个电商系统项目。为了更好地设计方案，我需要了解一些细节：

1. 目标用户群体是谁？（B2C 消费者 / B2B 商家 / 内部运营）
2. 预期的用户规模和订单量级是多少？
3. 是否有特定的技术栈要求？
4. 预期上线时间？

User: 1. B2C 消费者为主，未来可能扩展 B2B
2. 预计日活 10 万，日均订单 5000 单
3. 技术栈没有强制要求，但希望用云原生技术
4. 希望三个月内上线 MVP

Assistant: 明白了。让我确认一下需求摘要：

【项目概述】
- 项目类型：全新系统
- 核心功能：商品管理、订单管理、支付功能

【用户与规模】
- 主要用户：B2C 消费者
- 日活用户：10 万
- 日均订单：5000 单

【技术约束】
- 云原生技术栈
- MVP 上线：3 个月

【待确认】
1. 是否需要用户系统（注册/登录）？
2. 支付方式有哪些（微信/支付宝/银行卡）？
3. 是否需要营销功能（优惠券/活动）？

请确认以上信息是否准确，并回答待确认问题。

User: 需要用户系统，支持微信和支付宝支付，第一期不需要营销功能。

Assistant: 好的，需求已更新。当前需求完整度：85%

还需要确认：
1. 对系统可用性有什么要求？（如 99.9% SLA）
2. 是否有合规要求？（如 PCI-DSS 支付合规）
3. 团队规模和技术背景？

User: ...

[需求收集完成，进入方案生成阶段]

Assistant: 需求已确认完整，正在生成技术方案...

▶ 生成整体架构... ✓
▶ 生成业务架构... ✓
▶ 生成技术架构... ✓
▶ 生成数据架构... ✓
▶ 生成安全架构... ✓
▶ 生成部署架构... ✓
▶ 生成项目计划... ✓

方案已生成，保存至：~/.vibe-architect/solutions/sol-20260507-001/solution.md
```

### B. 示例输出文档结构

```markdown
# XXX系统技术方案

> 生成时间：2026-05-07
> 生成模型：Claude Sonnet 4.6

---

## 1. 整体架构

### 1.1 架构概述

本系统采用微服务架构，包含以下核心服务...

### 1.2 核心决策

| 决策项 | 选择 | 理由 |
|--------|------|------|
| 架构风格 | 微服务 | 业务边界清晰、独立扩展 |

### 1.3 架构图

```mermaid
flowchart TB
    subgraph 客户端
        Web[Web应用]
        App[移动App]
    end

    subgraph 接入层
        Gateway[API网关]
    end

    ...
```

---

## 2. 业务架构

...

---

## 3. 技术架构

...

---

## 4. 数据架构

...

---

## 5. 安全架构

...

---

## 6. 部署架构

...

---

## 7. 项目计划

...

---

## 附录

### A. 技术选型清单

| 层级 | 技术 | 版本 |
|------|------|------|
| ... | ... | ... |

### B. 风险清单

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| ... | ... | ... |
```
