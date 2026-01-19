"""Ideator agent - generates creative skill ideas."""

import os
import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, SystemMessage

from ..state import IdeaGenerationState
from ..prompts import IDEATOR_PROMPT


def get_llm():
    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        model="anthropic/claude-3.5-sonnet"
    )


def ideator(state: IdeaGenerationState) -> dict:
    """Generate creative skill ideas based on the theme."""
    llm = get_llm()

    theme = state.get("theme", "general productivity")
    existing_ideas = state.get("ideas", [])

    # Build context about existing ideas
    context = ""
    if existing_ideas:
        existing_names = [idea["name"] for idea in existing_ideas]
        context = f"\n\nAlready generated ideas (avoid duplicates): {', '.join(existing_names)}"

    messages = [
        SystemMessage(content=IDEATOR_PROMPT),
        {"role": "user", "content": f"Theme: {theme}{context}\n\nGenerate 5 new skill ideas."}
    ]

    response = llm.invoke(messages)

    # Parse the response
    try:
        content = response.content
        # Extract JSON from response
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        data = json.loads(content)
        new_ideas = data.get("ideas", [])

        # Add default scores
        for idea in new_ideas:
            idea["innovation_score"] = 0
            idea["feasibility_score"] = 0
            idea["utility_score"] = 0
            idea["generality_score"] = 0
            idea["total_score"] = 0
            if "resources_needed" not in idea:
                idea["resources_needed"] = []

        combined_ideas = existing_ideas + new_ideas

    except (json.JSONDecodeError, KeyError) as e:
        # If parsing fails, keep existing ideas
        combined_ideas = existing_ideas
        new_ideas = []

    return {
        "messages": [AIMessage(content=f"[Ideator] Generated {len(new_ideas)} new ideas. Total: {len(combined_ideas)}")],
        "ideas": combined_ideas,
        "iteration": state.get("iteration", 0) + 1
    }
