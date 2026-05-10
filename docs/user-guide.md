# Vibe Architect 用户手册

> 版本：v0.1.0
> 更新日期：2026-05-09

---

## 1. 简介

Vibe Architect 是一款面向技术架构师的 CLI 工具，通过大模型将业务需求转化为完整、可落地的技术方案。

**核心流程**：

```
描述需求 → 渐进式对话完善需求 → 自动生成技术方案 → 导出 Markdown 文档
```

---

## 2. 安装

```bash
pip install vibe-architect
```

或从源码安装：

```bash
git clone <repo-url>
cd Vibe-Architect
pip install -e .
```

---

## 3. 快速开始

### 3.1 配置 LLM 提供商

首次使用需配置 API Key：

```bash
# 配置 API Key
vibe config set-key <provider> <api-key>

# 设置默认模型
vibe config set-model <provider> <model-name>

# 设置 API 地址（可选，用于第三方代理）
vibe config set-url <provider> <base-url>

# 设置默认提供商
vibe config set-default <provider>
```

**示例 — 配置 DeepSeek**：

```bash
vibe config set-key anthropic sk-xxx
vibe config set-model anthropic deepseek-v4-pro
vibe config set-url anthropic https://api.deepseek.com/anthropic
vibe config set-default anthropic
```

**示例 — 配置智谱 GLM**：

```bash
vibe config set-key openai sk-xxx
vibe config set-model openai glm-5.1
vibe config set-url openai https://open.bigmodel.cn/api/paas/v4/
vibe config set-default openai
```

### 3.2 查看配置

```bash
vibe config list    # 列出所有提供商配置
vibe config show    # 显示当前默认提供商详情
```

### 3.3 开始对话

```bash
vibe new
```

输入你的项目需求，系统会：

1. **分析需求**：提取关键信息（业务目标、用户群体、功能范围等）
2. **澄清问题**：对缺失或模糊的信息生成针对性问题
3. **确认需求**：展示需求摘要供你确认
4. **生成方案**：自动生成完整技术方案

### 3.4 退出对话

在对话中输入 `quit`、`exit` 或 `q` 即可退出并保存。

---

## 4. 命令参考

### `vibe new`

开始新的需求对话。

| 选项 | 说明 |
|------|------|
| `--skip-welcome` | 跳过欢迎信息 |

### `vibe history`

查看对话历史。

| 子命令 | 说明 |
|--------|------|
| `show <id>` | 查看指定对话详情 |
| `delete <id>` | 删除指定对话 |
| `clear` | 清空所有历史 |

### `vibe config`

管理 LLM 提供商配置。

| 子命令 | 说明 |
|--------|------|
| `set-key <provider> <key>` | 设置 API Key |
| `set-model <provider> <model>` | 设置默认模型 |
| `set-url <provider> <url>` | 设置 API 地址 |
| `set-default <provider>` | 设置默认提供商 |
| `list` | 列出所有配置 |
| `show` | 显示当前默认提供商详情 |
| `clear` | 清除所有配置 |

### `vibe export`

导出已生成的方案。

| 子命令 | 说明 |
|--------|------|
| _(默认)_ | 导出最新方案为 Markdown |
| `list` | 列出所有已生成方案 |
| `show <id>` | 查看指定方案详情 |

| 选项 | 说明 |
|------|------|
| `--format <fmt>` | 导出格式：`markdown`（默认）、`json` |

### `vibe info`

显示系统信息（版本、数据目录、已配置提供商等）。

---

## 5. 支持的提供商

| 提供商 | Provider ID | 说明 |
|--------|-------------|------|
| OpenAI 兼容 | `openai` | OpenAI、智谱 GLM 等 OpenAI 兼容接口 |
| Anthropic 兼容 | `anthropic` | Anthropic Claude、DeepSeek Anthropic 接口等 |
| OpenRouter | `openrouter` | 聚合多模型的代理服务 |

---

## 6. 对话流程详解

### 6.1 需求收集阶段

系统会从以下维度分析你的需求：

| 维度 | 说明 | 示例问题 |
|------|------|----------|
| 业务目标 | 系统要解决的核心问题 | "系统的核心业务价值是什么？" |
| 用户群体 | 目标用户及规模 | "主要用户是谁？预计多少用户？" |
| 功能范围 | 核心功能与优先级 | "必须有哪些功能？优先级如何？" |
| 性能要求 | QPS、延迟、数据量 | "预期并发量是多少？" |
| 技术约束 | 技术栈限制、系统集成 | "有必须用的技术栈吗？" |

**完整性评分**：系统会实时评估需求完整度（0-100%），达到 70% 以上时会询问是否生成方案。

### 6.2 方案生成阶段

确认需求后，系统按以下顺序依次生成 7 个章节：

```
整体架构 → 业务架构 → 技术架构 → 数据架构 → 安全架构 → 部署架构 → 项目计划
```

每个章节基于前面已生成的内容作为上下文，确保方案的一致性。

### 6.3 输出

方案生成完成后，自动保存为 Markdown 文档，路径格式：

```
~/.vibe-architect/solutions/<solution-id>/solution.md
```

---

## 7. 数据存储

所有数据存储在 `~/.vibe-architect/` 目录下：

```
~/.vibe-architect/
├── config.yaml           # 全局配置
├── conversations/        # 对话历史
│   └── conv-<id>.json
├── solutions/            # 生成的方案
│   └── <solution-id>/
│       ├── solution.md   # Markdown 文档
│       ├── solution.json # 结构化数据
│       └── metadata.json # 元数据
└── cache/                # 临时缓存
```

---

## 8. 环境变量

可通过环境变量配置，**配置文件优先级高于环境变量**（base_url 除外，配置文件设置后会覆盖环境变量）：

| 环境变量 | 说明 |
|----------|------|
| `OPENAI_API_KEY` | OpenAI 提供商 API Key |
| `OPENAI_BASE_URL` | OpenAI 兼容接口地址 |
| `OPENAI_DEFAULT_MODEL` | OpenAI 默认模型 |
| `ANTHROPIC_API_KEY` | Anthropic 提供商 API Key |
| `ANTHROPIC_BASE_URL` | Anthropic 兼容接口地址 |
| `ANTHROPIC_DEFAULT_MODEL` | Anthropic 默认模型 |
| `OPENROUTER_API_KEY` | OpenRouter API Key |
| `DEFAULT_PROVIDER` | 默认提供商 |

---

## 9. 常见问题

### Q: 提示 "Coding Plan API key is not allowed" 怎么办？

这是百度千帆 Coding Plan 的限制，Coding Plan 端点不允许非编程类请求。解决方案：

1. 换用 DeepSeek、智谱等无此限制的提供商
2. 系统会自动用编程导向的提示词重试，但可能影响对话质量

### Q: 如何切换模型？

```bash
vibe config set-model <provider> <model-name>
```

### Q: 生成的方案在哪里？

```bash
vibe export list    # 查看所有方案
```

默认保存在 `~/.vibe-architect/solutions/` 下。

### Q: 对话中如何退出？

输入 `quit`、`exit` 或 `q`，对话会自动保存，可通过 `vibe history show <id>` 查看。
