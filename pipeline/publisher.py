"""Publisher - push skills to GitHub."""

import subprocess
from pathlib import Path
from typing import Optional


class GitHubPublisher:
    """Publish skills to GitHub repository."""

    def __init__(self, repo_path: str = None, remote: str = "origin", branch: str = "main"):
        self.repo_path = Path(repo_path or "Z:/AgentCC/skills/my-skills")
        self.remote = remote
        self.branch = branch

    def _run_git(self, *args) -> tuple[int, str, str]:
        """Run a git command in the repo directory."""
        result = subprocess.run(
            ["git"] + list(args),
            cwd=self.repo_path,
            capture_output=True,
            text=True
        )
        return result.returncode, result.stdout, result.stderr

    def check_status(self) -> dict:
        """Check git status."""
        code, stdout, stderr = self._run_git("status", "--porcelain")
        return {
            "has_changes": bool(stdout.strip()),
            "changes": stdout.strip().split("\n") if stdout.strip() else []
        }

    def add_skill(self, skill_path: Path) -> bool:
        """Add a skill directory to staging."""
        relative_path = skill_path.relative_to(self.repo_path) if skill_path.is_absolute() else skill_path
        code, _, stderr = self._run_git("add", str(relative_path))
        return code == 0

    def commit(self, message: str) -> bool:
        """Create a commit."""
        code, _, stderr = self._run_git("commit", "-m", message)
        return code == 0

    def push(self) -> bool:
        """Push to remote."""
        code, _, stderr = self._run_git("push", self.remote, self.branch)
        return code == 0

    def publish_skill(self, skill_name: str, skill_path: Path = None) -> dict:
        """Full workflow: add -> commit -> push."""
        result = {
            "skill_name": skill_name,
            "success": False,
            "commit_message": "",
            "errors": []
        }

        skill_path = skill_path or (self.repo_path / skill_name)

        if not skill_path.exists():
            result["errors"].append(f"Skill path does not exist: {skill_path}")
            return result

        try:
            # Add
            if not self.add_skill(skill_path):
                result["errors"].append("Failed to stage skill")
                return result

            # Check if there are changes to commit
            status = self.check_status()
            if not status["has_changes"]:
                result["errors"].append("No changes to commit")
                return result

            # Commit
            message = f"Add: {skill_name} skill (auto-generated)"
            result["commit_message"] = message
            if not self.commit(message):
                result["errors"].append("Failed to commit")
                return result

            # Push
            if not self.push():
                result["errors"].append("Failed to push")
                return result

            result["success"] = True

        except Exception as e:
            result["errors"].append(str(e))

        return result

    def publish_batch(self, skills: list[dict]) -> dict:
        """Publish multiple skills in one commit."""
        result = {
            "success": False,
            "published": [],
            "failed": [],
            "commit_message": "",
            "errors": []
        }

        # Add all skills
        for skill in skills:
            name = skill.get("name")
            path = Path(skill.get("path", self.repo_path / name))
            if self.add_skill(path):
                result["published"].append(name)
            else:
                result["failed"].append(name)

        if not result["published"]:
            result["errors"].append("No skills were staged")
            return result

        # Commit
        message = f"Add: {len(result['published'])} auto-generated skills\n\n"
        message += "\n".join(f"- {name}" for name in result["published"])
        result["commit_message"] = message

        if not self.commit(message):
            result["errors"].append("Failed to commit")
            return result

        # Push
        if not self.push():
            result["errors"].append("Failed to push")
            return result

        result["success"] = True
        return result
