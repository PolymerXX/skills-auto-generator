#!/usr/bin/env python3
"""
Skills Auto-Generator - Main Entry Point

Generate Claude Code skills automatically using multi-agent collaboration.

Usage:
    python main.py --theme "健身计划" --count 3
    python main.py --explore --count 5
    python main.py --theme "饮食规划" --review manual
"""

import argparse
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

from agent import get_idea_generation_app, get_skill_creation_app
from pipeline import SkillCreator, GitHubPublisher, QualityValidator


def load_config():
    """Load configuration from YAML files."""
    config_dir = Path(__file__).parent / "config"

    settings_path = config_dir / "settings.yaml"
    themes_path = config_dir / "themes.yaml"

    settings = {}
    themes = {}

    if settings_path.exists():
        with open(settings_path, encoding="utf-8") as f:
            settings = yaml.safe_load(f)

    if themes_path.exists():
        with open(themes_path, encoding="utf-8") as f:
            themes = yaml.safe_load(f)

    return settings, themes


def generate_ideas(theme: str, count: int = 5, config: dict = None) -> list:
    """Generate skill ideas for a theme."""
    print(f"\n🧠 Generating ideas for theme: {theme}")

    app = get_idea_generation_app()

    initial_state = {
        "messages": [],
        "theme": theme,
        "ideas": [],
        "iteration": 0,
        "phase": "divergence",
        "next_agent": "ideator",
        "max_iterations": config.get("idea_generation", {}).get("max_iterations", 3) if config else 3,
        "target_idea_count": count
    }

    result = app.invoke(initial_state)

    ideas = result.get("ideas", [])
    print(f"✅ Generated {len(ideas)} ideas")

    return ideas


def create_skill(idea: dict, config: dict = None) -> dict:
    """Create a skill from an idea."""
    print(f"\n🔨 Creating skill: {idea.get('name')}")

    app = get_skill_creation_app()

    initial_state = {
        "messages": [],
        "idea": idea,
        "spec": None,
        "skill_content": None,
        "test_results": None,
        "skill_path": None,
        "next_agent": "architect",
        "status": "designing"
    }

    result = app.invoke(initial_state)

    if result.get("status") == "complete":
        # Use SkillCreator to write and package
        paths = config.get("paths", {}) if config else {}
        creator = SkillCreator(
            skill_creator_path=paths.get("skill_creator"),
            output_path=paths.get("output")
        )

        skill_result = creator.create_skill(
            idea.get("name"),
            result.get("skill_content", {})
        )

        return {
            "name": idea.get("name"),
            "success": skill_result.get("success", False),
            "skill_path": skill_result.get("skill_path"),
            "package_path": skill_result.get("package_path"),
            "test_results": result.get("test_results", {}),
            "errors": skill_result.get("errors", [])
        }

    return {
        "name": idea.get("name"),
        "success": False,
        "errors": [f"Skill creation failed with status: {result.get('status')}"]
    }


def publish_skills(skills: list, config: dict = None) -> dict:
    """Publish created skills to GitHub."""
    print(f"\n📤 Publishing {len(skills)} skills to GitHub")

    github_config = config.get("github", {}) if config else {}
    publisher = GitHubPublisher(
        repo_path=github_config.get("repo_path"),
        remote=github_config.get("remote", "origin"),
        branch=github_config.get("branch", "main")
    )

    skill_data = [
        {"name": s["name"], "path": s["skill_path"]}
        for s in skills if s.get("success") and s.get("skill_path")
    ]

    if not skill_data:
        return {"success": False, "errors": ["No successful skills to publish"]}

    result = publisher.publish_batch(skill_data)
    return result


def main():
    parser = argparse.ArgumentParser(description="Skills Auto-Generator")
    parser.add_argument("--theme", type=str, help="Theme for skill generation")
    parser.add_argument("--explore", action="store_true", help="Explore random themes")
    parser.add_argument("--count", type=int, default=3, help="Number of skills to generate")
    parser.add_argument("--review", choices=["auto", "manual", "hybrid"], default="auto",
                        help="Review mode")
    parser.add_argument("--no-publish", action="store_true", help="Skip GitHub publishing")

    args = parser.parse_args()

    # Load environment
    load_dotenv()

    if not os.getenv("OPENROUTER_API_KEY"):
        print("❌ Error: OPENROUTER_API_KEY environment variable not set")
        return 1

    # Load config
    settings, themes = load_config()

    # Override review mode if specified
    if args.review:
        settings.setdefault("review", {})["mode"] = args.review

    # Determine theme
    if args.theme:
        theme = args.theme
    elif args.explore:
        # Pick from theme library
        import random
        all_themes = []
        for category in themes.values():
            if isinstance(category, list):
                all_themes.extend([t["name"] for t in category if isinstance(t, dict)])
        theme = random.choice(all_themes) if all_themes else "general productivity tools"
    else:
        theme = "general productivity tools"

    print(f"🚀 Skills Auto-Generator")
    print(f"   Theme: {theme}")
    print(f"   Count: {args.count}")
    print(f"   Review: {args.review}")
    print()

    # Phase 1: Generate ideas
    ideas = generate_ideas(theme, args.count * 2, settings)

    # Select top ideas
    sorted_ideas = sorted(ideas, key=lambda x: x.get("total_score", 0), reverse=True)
    selected_ideas = sorted_ideas[:args.count]

    print(f"\n📋 Selected {len(selected_ideas)} ideas for creation:")
    for i, idea in enumerate(selected_ideas, 1):
        print(f"   {i}. {idea.get('name')} (score: {idea.get('total_score', 'N/A')})")

    # Phase 2: Create skills
    created_skills = []
    for idea in selected_ideas:
        result = create_skill(idea, settings)
        created_skills.append(result)

        if result.get("success"):
            print(f"   ✅ {idea.get('name')}")
        else:
            print(f"   ❌ {idea.get('name')}: {result.get('errors', [])}")

    # Phase 3: Validate and publish
    validator = QualityValidator(settings.get("review", {}))

    successful = [s for s in created_skills if s.get("success")]
    print(f"\n📊 Results: {len(successful)}/{len(created_skills)} skills created successfully")

    if successful and not args.no_publish and settings.get("github", {}).get("auto_push", True):
        publish_result = publish_skills(successful, settings)
        if publish_result.get("success"):
            print(f"✅ Published to GitHub")
        else:
            print(f"⚠️ Publishing failed: {publish_result.get('errors', [])}")

    return 0


if __name__ == "__main__":
    exit(main())
