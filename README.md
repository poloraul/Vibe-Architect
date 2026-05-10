# Vibe Architect

A CLI tool that transforms business requirements into complete technical solutions using LLM.

## Features

- **Requirement Structuring**: Transform vague requirements into clear, complete specifications through progressive dialogue
- **Traceable Solutions**: Every technical decision has reasoning and justification
- **Standardized Output**: Generate multi-perspective architecture documentation

## Installation

```bash
pip install vibe-architect
```

## Quick Start

1. Configure your LLM provider:
```bash
vibe config set-key anthropic
```

2. Start a new conversation:
```bash
vibe new
```

3. View history:
```bash
vibe history
```

## Commands

| Command | Description |
|---------|-------------|
| `vibe new` | Start a new requirements conversation |
| `vibe history` | View conversation history |
| `vibe config` | Configure LLM providers |
| `vibe export` | Export solutions |

## Supported Providers

- **Anthropic** (Claude)
- **OpenAI** (GPT-4)
- **OpenRouter** (Multiple models)

## License

MIT
