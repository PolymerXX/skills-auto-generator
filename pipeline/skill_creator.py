"""Skill Creator - integrates with skill-creator scripts."""

import os
import subprocess
import shutil
from pathlib import Path
from typing import Optional


class SkillCreator:
    """Create skills using the skill-creator toolchain."""

    def __init__(self, skill_creator_path: str = None, output_path: str = None):
        self.skill_creator_path = Path(skill_creator_path or "Z:/AgentCC/skills/skills/skill-creator")
        self.output_path = Path(output_path or "Z:/AgentCC/skills/my-skills")
        self.output_path.mkdir(parents=True, exist_ok=True)

    def init_skill(self, name: str) -> Path:
        """Initialize a new skill directory."""
        init_script = self.skill_creator_path / "scripts" / "init_skill.py"

        result = subprocess.run(
            ["python", str(init_script), name, "--path", str(self.output_path)],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise RuntimeError(f"Failed to init skill: {result.stderr}")

        return self.output_path / name

    def write_skill_content(self, skill_path: Path, content: dict):
        """Write skill content to the skill directory."""
        # Write SKILL.md
        skill_md = content.get("skill_md", "")
        if skill_md:
            (skill_path / "SKILL.md").write_text(skill_md, encoding="utf-8")

        # Write scripts
        scripts = content.get("scripts", {})
        if scripts:
            scripts_dir = skill_path / "scripts"
            scripts_dir.mkdir(exist_ok=True)
            for filename, code in scripts.items():
                (scripts_dir / filename).write_text(code, encoding="utf-8")

        # Write references
        references = content.get("references", {})
        if references:
            refs_dir = skill_path / "references"
            refs_dir.mkdir(exist_ok=True)
            for filename, content_text in references.items():
                (refs_dir / filename).write_text(content_text, encoding="utf-8")

        # Write assets
        assets = content.get("assets", {})
        if assets:
            assets_dir = skill_path / "assets"
            assets_dir.mkdir(exist_ok=True)
            for filename, content_text in assets.items():
                (assets_dir / filename).write_text(content_text, encoding="utf-8")

    def cleanup_examples(self, skill_path: Path):
        """Remove example files created by init_skill."""
        example_files = [
            skill_path / "scripts" / "example.py",
            skill_path / "references" / "api_reference.md",
            skill_path / "assets" / "example_asset.txt",
        ]

        for f in example_files:
            if f.exists():
                f.unlink()

        # Remove empty directories
        for dirname in ["scripts", "references", "assets"]:
            d = skill_path / dirname
            if d.exists() and not any(d.iterdir()):
                d.rmdir()

    def validate_skill(self, skill_path: Path) -> tuple[bool, str]:
        """Validate a skill using quick_validate.py."""
        validate_script = self.skill_creator_path / "scripts" / "quick_validate.py"

        result = subprocess.run(
            ["python", str(validate_script), str(skill_path)],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            return True, "Validation passed"
        else:
            return False, result.stdout + result.stderr

    def package_skill(self, skill_path: Path, output_dir: Path = None) -> Optional[Path]:
        """Package a skill into a .skill file."""
        package_script = self.skill_creator_path / "scripts" / "package_skill.py"
        output_dir = output_dir or skill_path.parent

        result = subprocess.run(
            ["python", str(package_script), str(skill_path), str(output_dir)],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            print(f"Package failed: {result.stderr}")
            return None

        # Find the generated .skill file
        skill_name = skill_path.name
        skill_file = output_dir / f"{skill_name}.skill"
        if skill_file.exists():
            return skill_file
        return None

    def create_skill(self, name: str, content: dict) -> dict:
        """Full workflow: init -> write -> cleanup -> validate -> package."""
        result = {
            "name": name,
            "success": False,
            "skill_path": None,
            "package_path": None,
            "errors": []
        }

        try:
            # Initialize
            skill_path = self.init_skill(name)
            result["skill_path"] = str(skill_path)

            # Write content
            self.write_skill_content(skill_path, content)

            # Cleanup example files
            self.cleanup_examples(skill_path)

            # Validate
            valid, msg = self.validate_skill(skill_path)
            if not valid:
                result["errors"].append(f"Validation failed: {msg}")
                return result

            # Package
            package_path = self.package_skill(skill_path)
            if package_path:
                result["package_path"] = str(package_path)
                result["success"] = True
            else:
                result["errors"].append("Packaging failed")

        except Exception as e:
            result["errors"].append(str(e))

        return result
