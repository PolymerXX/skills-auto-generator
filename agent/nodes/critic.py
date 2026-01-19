"""Critic agent - evaluates skill ideas."""

import os
import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, SystemMessage

from ..state import IdeaGenerationState
from ..prompts import CRITIC_PROMPT


def get_llm():
    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        model="anthropic/claude-3.5-sonnet"
    )


def critic(state: IdeaGenerationState) -> dict:
    """Evaluate and score skill ideas."""
    llm = get_llm()

    ideas = state.get("ideas", [])

    # Only evaluate ideas without scores
    ideas_to_evaluate = [
        idea for idea in ideas
        if idea.get("total_score", 0) == 0
    ]

    if not ideas_to_evaluate:
        return {
            "messages": [AIMessage(content="[Critic] No new ideas to evaluate.")],
        }

    # Prepare ideas for evaluation
    ideas_text = json.dumps(ideas_to_evaluate, indent=2)

    messages = [
        SystemMessage(content=CRITIC_PROMPT),
        {"role": "user", "content": f"Evaluate these skill ideas:\n\n{ideas_text}"}
    ]

    response = llm.invoke(messages)

    # Parse evaluations
    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        data = json.loads(content)
        evaluations = {e["name"]: e for e in data.get("evaluations", [])}

        # Update ideas with scores
        for idea in ideas:
            if idea["name"] in evaluations:
                eval_data = evaluations[idea["name"]]
                scores = eval_data.get("scores", {})
                idea["innovation_score"] = scores.get("innovation", 5)
                idea["feasibility_score"] = scores.get("feasibility", 5)
                idea["utility_score"] = scores.get("utility", 5)
                idea["generality_score"] = scores.get("generality", 5)
                idea["total_score"] = eval_data.get("total_score", 5)
                idea["improvements"] = eval_data.get("improvements", [])

    except (json.JSONDecodeError, KeyError):
        # Keep ideas unchanged if parsing fails
        pass

    evaluated_count = len(ideas_to_evaluate)
    avg_score = sum(i.get("total_score", 0) for i in ideas) / len(ideas) if ideas else 0

    return {
        "messages": [AIMessage(content=f"[Critic] Evaluated {evaluated_count} ideas. Average score: {avg_score:.2f}")],
        "ideas": ideas
    }
