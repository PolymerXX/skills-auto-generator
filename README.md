# Skills Auto-Generator

A multi-agent system that automatically generates high-quality Claude Code skills through AI-powered brainstorming and collaboration.

## Overview

This project enables Claude Code to **self-enhance** by automatically creating new skills. It uses a multi-agent architecture powered by LangGraph, where different AI agents collaborate to:

1. **Brainstorm** creative skill ideas
2. **Evaluate** and refine those ideas
3. **Implement** complete skill packages
4. **Publish** them to GitHub

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Phase 1: Idea Generation                    │
│   Ideator → Critic → Synthesizer → Curator                  │
│            (supervised by Supervisor agent)                  │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                  Phase 2: Skill Creation                     │
│   Architect → Developer → Tester → skill-creator            │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                  Phase 3: Publishing                         │
│   Validator → Publisher → GitHub                             │
└─────────────────────────────────────────────────────────────┘
```

## Agents

### Phase 1: Idea Generation
| Agent | Role |
|-------|------|
| **Ideator** | Divergent thinking, generates creative skill concepts |
| **Critic** | Evaluates feasibility, identifies weaknesses |
| **Synthesizer** | Combines and enhances ideas |
| **Curator** | Selects top ideas based on quality scores |
| **Supervisor** | Orchestrates the brainstorming process |

### Phase 2: Skill Creation
| Agent | Role |
|-------|------|
| **Architect** | Designs skill structure and specifications |
| **Developer** | Implements SKILL.md and resources |
| **Tester** | Validates functionality and quality |

## Quick Start

### Prerequisites

```bash
pip install -r requirements.txt
```

Set your OpenRouter API key:
```bash
export OPENROUTER_API_KEY="your-key-here"
```

### Usage

```bash
# Generate skills for a specific theme
python main.py --theme "健身计划" --count 3

# Explore random themes from the library
python main.py --explore --count 5

# Generate with manual review
python main.py --theme "饮食规划" --review manual

# Skip GitHub publishing
python main.py --theme "投资理财" --no-publish
```

## Configuration

### `config/settings.yaml`

```yaml
# Review mode: auto | manual | hybrid
review:
  mode: "auto"
  auto_publish:
    min_quality_score: 7.5
  hybrid:
    auto_if_score_above: 8.5

# Output paths
paths:
  skill_creator: "path/to/skill-creator"
  output: "path/to/output"
```

### `config/themes.yaml`

Pre-configured theme library with categories:
- **Life Guidance**: fitness, diet, sleep, meditation
- **Professional**: investment, career, learning
- **Entertainment**: fortune telling, horoscope, tarot
- **Creative**: writing, poetry, music, art
- **Technical**: API development, data analysis, ML

## Project Structure

```
skills-auto-generator/
├── agent/
│   ├── nodes/           # Agent implementations
│   │   ├── ideator.py
│   │   ├── critic.py
│   │   ├── synthesizer.py
│   │   ├── curator.py
│   │   ├── supervisor.py
│   │   ├── architect.py
│   │   ├── developer.py
│   │   └── tester.py
│   ├── graph.py         # LangGraph definitions
│   ├── state.py         # State schemas
│   └── prompts.py       # Prompt templates
├── pipeline/
│   ├── skill_creator.py # Integration with skill-creator
│   ├── validator.py     # Quality validation
│   └── publisher.py     # GitHub publishing
├── config/
│   ├── settings.yaml
│   └── themes.yaml
├── runners/
│   └── cli.py           # CLI entry point
├── main.py              # Main entry point
├── SKILL.md             # Self-definition as a Claude Code skill
└── requirements.txt
```

## Quality Scoring

Ideas are evaluated on four dimensions:

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Innovation | 25% | Uniqueness and novelty |
| Feasibility | 30% | Technical implementability |
| Utility | 25% | Practical value to users |
| Generality | 20% | Breadth of applicability |

## Running as a Claude Code Skill

This project can itself run as a Claude Code skill. When installed, users can say:

- "Generate a skill for fitness planning"
- "Create a new skill about investment"
- "Expand my capabilities with a meditation guide"

## License

MIT
