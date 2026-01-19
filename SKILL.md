---
name: skills-auto-generator
description: Automatically generate new Claude Code skills using multi-agent collaboration. Use when users ask to create a new skill, generate skills for a topic, expand Claude's capabilities, or automate skill creation. Triggers on requests like "generate a skill for X", "create a new skill", "I need a skill for Y", or "expand my capabilities with Z".
---

# Skills Auto-Generator

Generate high-quality Claude Code skills automatically through multi-agent brainstorming and creation.

## Quick Start

```bash
# Generate skills for a specific theme
python main.py --theme "健身计划" --count 3

# Explore random themes
python main.py --explore --count 5

# Generate with manual review
python main.py --theme "饮食规划" --review manual
```

## Workflow

1. **Idea Generation** (Phase 1)
   - Ideator generates creative skill concepts
   - Critic evaluates feasibility and value
   - Synthesizer combines and enhances ideas
   - Curator selects the best ideas

2. **Skill Creation** (Phase 2)
   - Architect designs skill structure
   - Developer implements SKILL.md and resources
   - Tester validates quality

3. **Publishing** (Phase 3)
   - Validator checks quality scores
   - Publisher pushes to GitHub
   - Skills available for installation

## Usage Examples

**Generate fitness skills:**
```
User: "生成关于健身的技能"
Action: python main.py --theme "健身计划指导" --count 3
```

**Create fortune-telling skill:**
```
User: "我需要一个算命技能"
Action: python main.py --theme "算命占卜" --count 1
```

**Explore new skills:**
```
User: "帮我发现一些有趣的新技能"
Action: python main.py --explore --count 5
```

## Configuration

Edit `config/settings.yaml` to customize:
- Review mode (auto/manual/hybrid)
- Quality thresholds
- Output paths
- GitHub settings

## Theme Library

See `config/themes.yaml` for available themes:
- Life guidance (fitness, diet, sleep, meditation)
- Professional (investment, career, learning)
- Entertainment (fortune telling, horoscope, games)
- Creative (writing, poetry, music, art)
