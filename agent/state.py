"""State definitions for the Skills Auto-Generator agents."""

from typing import Annotated, TypedDict, Optional
from langgraph.graph.message import add_messages


class SkillIdea(TypedDict):
    """A single skill idea."""
    name: str
    description: str
    category: str
    innovation_score: float
    feasibility_score: float
    utility_score: float
    generality_score: float
    total_score: float
    triggers: list[str]
    resources_needed: list[str]


class IdeaGenerationState(TypedDict):
    """State for the idea generation phase."""
    messages: Annotated[list, add_messages]
    theme: str
    ideas: list[SkillIdea]
    iteration: int
    phase: str  # "divergence" | "convergence"
    next_agent: str
    max_iterations: int
    target_idea_count: int


class SkillSpec(TypedDict):
    """Specification for a skill to be created."""
    name: str
    description: str
    structure_type: str  # "workflow-based" | "task-based" | "reference-based"
    sections: list[dict]
    scripts: list[dict]
    references: list[dict]
    assets: list[dict]
    test_cases: list[dict]


class SkillCreationState(TypedDict):
    """State for the skill creation phase."""
    messages: Annotated[list, add_messages]
    idea: SkillIdea
    spec: Optional[SkillSpec]
    skill_content: Optional[dict]
    test_results: Optional[dict]
    skill_path: Optional[str]
    next_agent: str
    status: str  # "designing" | "developing" | "testing" | "complete" | "failed"


class PipelineState(TypedDict):
    """State for the full pipeline."""
    messages: Annotated[list, add_messages]
    theme: str
    ideas: list[SkillIdea]
    created_skills: list[str]
    failed_skills: list[str]
    review_mode: str  # "auto" | "manual" | "hybrid"
    pending_review: list[str]
    published: list[str]
