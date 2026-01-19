"""Architect agent - designs skill specifications."""

import os
import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, SystemMessage

from ..state import SkillCreationState
from ..prompts import ARCHITECT_PROMPT


def get_llm():
    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        model="anthropic/claude-3.5-sonnet"
    )


def architect(state: SkillCreationState) -> dict:
    """Design the specification for a skill."""
    llm = get_llm()

    idea = state.get("idea", {})

    if not idea:
        return {
            "messages": [AIMessage(content="[Architect] No idea provided.")],
            "status": "failed"
        }

    idea_text = json.dumps(idea, indent=2)

    messages = [
        SystemMessage(content=ARCHITECT_PROMPT),
        {"role": "user", "content": f"Design a skill specification for:\n\n{idea_text}"}
    ]

    response = llm.invoke(messages)

    # Parse specification
    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        data = json.loads(content)
        spec = data.get("spec", {})

        return {
            "messages": [AIMessage(content=f"[Architect] Designed specification for {spec.get('name', 'skill')}")],
            "spec": spec,
            "next_agent": "developer",
            "status": "designing"
        }

    except (json.JSONDecodeError, KeyError) as e:
        return {
            "messages": [AIMessage(content=f"[Architect] Failed to parse specification: {e}")],
            "status": "failed"
        }
