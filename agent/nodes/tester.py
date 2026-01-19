"""Tester agent - validates skill content."""

import os
import json
import re
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, SystemMessage

from ..state import SkillCreationState
from ..prompts import TESTER_PROMPT


def get_llm():
    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        model="anthropic/claude-3.5-sonnet"
    )


def validate_yaml_frontmatter(skill_md: str) -> tuple[bool, list[str]]:
    """Validate YAML frontmatter in SKILL.md."""
    issues = []

    if not skill_md.startswith("---"):
        issues.append("SKILL.md must start with ---")
        return False, issues

    parts = skill_md.split("---")
    if len(parts) < 3:
        issues.append("Invalid YAML frontmatter structure")
        return False, issues

    frontmatter = parts[1].strip()

    # Check required fields
    if "name:" not in frontmatter:
        issues.append("Missing 'name' in frontmatter")
    if "description:" not in frontmatter:
        issues.append("Missing 'description' in frontmatter")

    # Validate name format
    name_match = re.search(r'name:\s*([^\n]+)', frontmatter)
    if name_match:
        name = name_match.group(1).strip().strip('"\'')
        if not re.match(r'^[a-z][a-z0-9-]*[a-z0-9]$', name) and len(name) > 1:
            if not re.match(r'^[a-z]$', name):
                issues.append(f"Name '{name}' should be hyphen-case")

    return len(issues) == 0, issues


def validate_python_syntax(scripts: dict) -> tuple[bool, list[str]]:
    """Validate Python syntax in scripts."""
    issues = []

    for filename, content in scripts.items():
        if filename.endswith('.py'):
            try:
                compile(content, filename, 'exec')
            except SyntaxError as e:
                issues.append(f"Syntax error in {filename}: {e}")

    return len(issues) == 0, issues


def tester(state: SkillCreationState) -> dict:
    """Test and validate the skill."""
    llm = get_llm()

    skill_content = state.get("skill_content", {})
    spec = state.get("spec", {})

    if not skill_content:
        return {
            "messages": [AIMessage(content="[Tester] No skill content to test.")],
            "status": "failed"
        }

    all_issues = []
    all_warnings = []

    # Validate SKILL.md
    skill_md = skill_content.get("skill_md", "")
    valid, issues = validate_yaml_frontmatter(skill_md)
    if not valid:
        all_issues.extend(issues)

    # Validate scripts
    scripts = skill_content.get("scripts", {})
    valid, issues = validate_python_syntax(scripts)
    if not valid:
        all_issues.extend(issues)

    # Check content length
    if len(skill_md) > 50000:
        all_warnings.append("SKILL.md is very long (>50k chars)")

    # Use LLM for quality assessment
    content_text = json.dumps(skill_content, indent=2)[:10000]  # Truncate for context

    messages = [
        SystemMessage(content=TESTER_PROMPT),
        {"role": "user", "content": f"Validate this skill:\n\n{content_text}"}
    ]

    response = llm.invoke(messages)

    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        data = json.loads(content)
        test_results = data.get("test_results", {})

        # Merge issues
        test_results["issues"] = all_issues + test_results.get("issues", [])
        test_results["warnings"] = all_warnings + test_results.get("warnings", [])

        # Determine status
        if len(test_results["issues"]) > 0:
            status = "failed"
            recommendation = "needs_revision"
        else:
            status = "complete"
            recommendation = test_results.get("recommendation", "ready_to_publish")

        test_results["recommendation"] = recommendation

        return {
            "messages": [AIMessage(content=f"[Tester] Validation complete. Issues: {len(test_results['issues'])}, Quality: {test_results.get('quality_score', 'N/A')}")],
            "test_results": test_results,
            "status": status,
            "next_agent": "FINISH"
        }

    except (json.JSONDecodeError, KeyError) as e:
        return {
            "messages": [AIMessage(content=f"[Tester] Validation failed: {e}")],
            "test_results": {"issues": all_issues, "warnings": all_warnings, "passed": False},
            "status": "failed"
        }
