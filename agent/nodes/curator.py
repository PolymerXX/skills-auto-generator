"""Curator agent - selects the best ideas."""

import os
import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, SystemMessage

from ..state import IdeaGenerationState
from ..prompts import CURATOR_PROMPT


def get_llm():
    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        model="anthropic/claude-3.5-sonnet"
    )


def curator(state: IdeaGenerationState) -> dict:
    """Select the best skill ideas for implementation."""
    llm = get_llm()

    ideas = state.get("ideas", [])

    if not ideas:
        return {
            "messages": [AIMessage(content="[Curator] No ideas to curate.")],
            "next_agent": "FINISH"
        }

    # Prepare ideas with scores for curation
    ideas_text = json.dumps(ideas, indent=2)

    messages = [
        SystemMessage(content=CURATOR_PROMPT),
        {"role": "user", "content": f"Select the best ideas from:\n\n{ideas_text}"}
    ]

    response = llm.invoke(messages)

    # Parse curated selection
    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        data = json.loads(content)
        selected = data.get("selected_ideas", [])
        rejected = data.get("rejected_ideas", [])

        # Update ideas with selection info
        selected_names = {s["name"] for s in selected}
        final_ideas = []

        for idea in ideas:
            if idea["name"] in selected_names:
                # Find the selected version with rank
                for s in selected:
                    if s["name"] == idea["name"]:
                        idea["rank"] = s.get("rank", 99)
                        idea["recommendation"] = s.get("recommendation", "")
                        idea["implementation_priority"] = s.get("implementation_priority", "medium")
                        break
                final_ideas.append(idea)

        # Sort by rank
        final_ideas.sort(key=lambda x: x.get("rank", 99))

    except (json.JSONDecodeError, KeyError):
        # If parsing fails, select top ideas by score
        final_ideas = sorted(ideas, key=lambda x: x.get("total_score", 0), reverse=True)[:5]

    return {
        "messages": [AIMessage(content=f"[Curator] Selected {len(final_ideas)} ideas for implementation.")],
        "ideas": final_ideas,
        "next_agent": "FINISH"
    }
