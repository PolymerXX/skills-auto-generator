"""Developer agent - implements skill content."""

import os
import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, SystemMessage

from ..state import SkillCreationState
from ..prompts import DEVELOPER_PROMPT


def get_llm():
    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        model="anthropic/claude-3.5-sonnet"
    )


def developer(state: SkillCreationState) -> dict:
    """Implement the skill based on specification."""
    llm = get_llm()

    spec = state.get("spec", {})

    if not spec:
        return {
            "messages": [AIMessage(content="[Developer] No specification provided.")],
            "status": "failed"
        }

    spec_text = json.dumps(spec, indent=2)

    messages = [
        SystemMessage(content=DEVELOPER_PROMPT),
        {"role": "user", "content": f"Implement this skill:\n\n{spec_text}"}
    ]

    response = llm.invoke(messages)

    # Parse skill content
    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        data = json.loads(content)
        skill_content = data.get("skill_content", {})

        return {
            "messages": [AIMessage(content=f"[Developer] Implemented skill with {len(skill_content.get('scripts', {}))} scripts")],
            "skill_content": skill_content,
            "next_agent": "tester",
            "status": "developing"
        }

    except (json.JSONDecodeError, KeyError) as e:
        return {
            "messages": [AIMessage(content=f"[Developer] Failed to parse content: {e}")],
            "status": "failed"
        }
