"""LangGraph graph definitions for Skills Auto-Generator."""

from langgraph.graph import StateGraph, END

from .state import IdeaGenerationState, SkillCreationState
from .nodes import (
    ideator, critic, synthesizer, curator, supervisor,
    architect, developer, tester
)


def route_idea_generation(state: IdeaGenerationState) -> str:
    """Route to the next agent in idea generation."""
    next_agent = state.get("next_agent", "ideator")
    if next_agent == "FINISH":
        return END
    return next_agent


def route_skill_creation(state: SkillCreationState) -> str:
    """Route to the next agent in skill creation."""
    next_agent = state.get("next_agent", "architect")
    if next_agent == "FINISH":
        return END
    return next_agent


def create_idea_generation_graph() -> StateGraph:
    """Create the idea generation graph."""
    graph = StateGraph(IdeaGenerationState)

    # Add nodes
    graph.add_node("supervisor", supervisor)
    graph.add_node("ideator", ideator)
    graph.add_node("critic", critic)
    graph.add_node("synthesizer", synthesizer)
    graph.add_node("curator", curator)

    # Set entry point
    graph.set_entry_point("supervisor")

    # Add edges from supervisor to agents
    graph.add_conditional_edges(
        "supervisor",
        route_idea_generation,
        {
            "ideator": "ideator",
            "critic": "critic",
            "synthesizer": "synthesizer",
            "curator": "curator",
            END: END
        }
    )

    # All agents return to supervisor
    graph.add_edge("ideator", "supervisor")
    graph.add_edge("critic", "supervisor")
    graph.add_edge("synthesizer", "supervisor")
    graph.add_edge("curator", END)  # Curator ends the process

    return graph.compile()


def create_skill_creation_graph() -> StateGraph:
    """Create the skill creation graph."""
    graph = StateGraph(SkillCreationState)

    # Add nodes
    graph.add_node("architect", architect)
    graph.add_node("developer", developer)
    graph.add_node("tester", tester)

    # Set entry point
    graph.set_entry_point("architect")

    # Sequential flow: architect -> developer -> tester
    graph.add_edge("architect", "developer")
    graph.add_edge("developer", "tester")

    # Tester can loop back or finish
    graph.add_conditional_edges(
        "tester",
        route_skill_creation,
        {
            "developer": "developer",  # Revision needed
            END: END
        }
    )

    return graph.compile()


# Compiled graphs
idea_generation_app = None
skill_creation_app = None


def get_idea_generation_app():
    """Get or create the idea generation app."""
    global idea_generation_app
    if idea_generation_app is None:
        idea_generation_app = create_idea_generation_graph()
    return idea_generation_app


def get_skill_creation_app():
    """Get or create the skill creation app."""
    global skill_creation_app
    if skill_creation_app is None:
        skill_creation_app = create_skill_creation_graph()
    return skill_creation_app
