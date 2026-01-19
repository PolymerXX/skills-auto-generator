"""Supervisor agent - orchestrates the idea generation process."""

import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, SystemMessage

from ..state import IdeaGenerationState
from ..prompts import SUPERVISOR_PROMPT


def get_llm():
    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        model="anthropic/claude-3-haiku-20240307"  # Use faster model for routing
    )


def supervisor(state: IdeaGenerationState) -> dict:
    """Decide the next step in the idea generation process."""
    llm = get_llm()

    iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", 3)
    ideas = state.get("ideas", [])
    target_count = state.get("target_idea_count", 10)
    phase = state.get("phase", "divergence")

    # Count evaluated ideas
    evaluated_ideas = [i for i in ideas if i.get("total_score", 0) > 0]
    high_quality_ideas = [i for i in ideas if i.get("total_score", 0) >= 7.0]

    # Decision logic
    if len(high_quality_ideas) >= target_count:
        next_agent = "curator"
        phase = "convergence"
    elif iteration >= max_iterations:
        next_agent = "curator"
        phase = "convergence"
    elif len(ideas) == 0:
        next_agent = "ideator"
        phase = "divergence"
    elif len(evaluated_ideas) < len(ideas):
        next_agent = "critic"
        phase = "divergence"
    elif iteration < 2 and len(ideas) < target_count * 2:
        next_agent = "ideator"
        phase = "divergence"
    elif len(ideas) >= 5 and iteration >= 1:
        next_agent = "synthesizer"
        phase = "convergence"
    else:
        next_agent = "ideator"
        phase = "divergence"

    # Build status message
    prompt = SUPERVISOR_PROMPT.format(
        phase=phase,
        iteration=iteration,
        max_iterations=max_iterations,
        idea_count=len(ideas),
        target_count=target_count
    )

    return {
        "messages": [AIMessage(content=f"[Supervisor] Phase: {phase}, Iteration: {iteration}, Ideas: {len(ideas)}, Next: {next_agent}")],
        "next_agent": next_agent,
        "phase": phase
    }
