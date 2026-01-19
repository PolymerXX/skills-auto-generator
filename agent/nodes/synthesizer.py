"""Synthesizer agent - combines and enhances ideas."""

import os
import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, SystemMessage

from ..state import IdeaGenerationState
from ..prompts import SYNTHESIZER_PROMPT


def get_llm():
    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        model="anthropic/claude-3.5-sonnet"
    )


def synthesizer(state: IdeaGenerationState) -> dict:
    """Combine and enhance skill ideas."""
    llm = get_llm()

    ideas = state.get("ideas", [])

    if len(ideas) < 2:
        return {
            "messages": [AIMessage(content="[Synthesizer] Not enough ideas to synthesize.")],
        }

    # Find ideas with improvement suggestions
    ideas_with_feedback = [
        idea for idea in ideas
        if idea.get("improvements")
    ]

    # Prepare context
    ideas_text = json.dumps(ideas, indent=2)

    messages = [
        SystemMessage(content=SYNTHESIZER_PROMPT),
        {"role": "user", "content": f"Synthesize and enhance these ideas:\n\n{ideas_text}"}
    ]

    response = llm.invoke(messages)

    # Parse synthesized ideas
    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        data = json.loads(content)
        synthesized = data.get("synthesized_ideas", [])

        # Add default fields to synthesized ideas
        for idea in synthesized:
            idea["innovation_score"] = 0
            idea["feasibility_score"] = 0
            idea["utility_score"] = 0
            idea["generality_score"] = 0
            idea["total_score"] = 0
            idea["resources_needed"] = idea.get("resources_needed", [])

        # Add synthesized ideas to the list
        existing_names = {idea["name"] for idea in ideas}
        new_synthesized = [i for i in synthesized if i["name"] not in existing_names]
        ideas = ideas + new_synthesized

    except (json.JSONDecodeError, KeyError):
        new_synthesized = []

    return {
        "messages": [AIMessage(content=f"[Synthesizer] Created {len(new_synthesized)} synthesized ideas. Total: {len(ideas)}")],
        "ideas": ideas
    }
