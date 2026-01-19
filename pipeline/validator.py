"""Validator - quality validation and review workflow."""

from typing import Optional
from pathlib import Path


class QualityValidator:
    """Validate skill quality and manage review workflow."""

    def __init__(self, config: dict = None):
        self.config = config or {
            "mode": "auto",
            "min_quality_score": 7.5,
            "auto_if_score_above": 8.5
        }

    def calculate_quality_score(self, test_results: dict) -> float:
        """Calculate overall quality score from test results."""
        if not test_results:
            return 0.0

        # Base score from test results
        base_score = test_results.get("quality_score", 5.0)

        # Penalties
        issues = test_results.get("issues", [])
        warnings = test_results.get("warnings", [])

        penalty = len(issues) * 1.0 + len(warnings) * 0.3
        score = max(0, base_score - penalty)

        return round(score, 2)

    def should_auto_publish(self, score: float) -> bool:
        """Determine if skill should be auto-published."""
        mode = self.config.get("mode", "auto")

        if mode == "auto":
            return score >= self.config.get("min_quality_score", 7.5)
        elif mode == "hybrid":
            return score >= self.config.get("auto_if_score_above", 8.5)
        else:  # manual
            return False

    def needs_review(self, score: float) -> bool:
        """Determine if skill needs manual review."""
        mode = self.config.get("mode", "auto")

        if mode == "manual":
            return True
        elif mode == "hybrid":
            return score < self.config.get("auto_if_score_above", 8.5)
        else:  # auto
            return score < self.config.get("min_quality_score", 7.5)

    def validate(self, skill_data: dict) -> dict:
        """Full validation workflow."""
        result = {
            "skill_name": skill_data.get("name", "unknown"),
            "quality_score": 0.0,
            "auto_publish": False,
            "needs_review": True,
            "recommendation": "reject",
            "issues": [],
            "warnings": []
        }

        test_results = skill_data.get("test_results", {})

        # Calculate score
        score = self.calculate_quality_score(test_results)
        result["quality_score"] = score
        result["issues"] = test_results.get("issues", [])
        result["warnings"] = test_results.get("warnings", [])

        # Determine action
        if score >= 8.5:
            result["recommendation"] = "ready_to_publish"
            result["auto_publish"] = self.should_auto_publish(score)
            result["needs_review"] = not result["auto_publish"]
        elif score >= 7.0:
            result["recommendation"] = "review_recommended"
            result["auto_publish"] = self.should_auto_publish(score)
            result["needs_review"] = True
        elif score >= 5.0:
            result["recommendation"] = "needs_revision"
            result["auto_publish"] = False
            result["needs_review"] = True
        else:
            result["recommendation"] = "reject"
            result["auto_publish"] = False
            result["needs_review"] = False

        return result


class ReviewQueue:
    """Manage skills pending review."""

    def __init__(self):
        self.pending: list[dict] = []
        self.approved: list[dict] = []
        self.rejected: list[dict] = []

    def add_to_queue(self, skill_data: dict):
        """Add a skill to the review queue."""
        self.pending.append(skill_data)

    def approve(self, skill_name: str) -> Optional[dict]:
        """Approve a skill in the queue."""
        for i, skill in enumerate(self.pending):
            if skill.get("name") == skill_name:
                skill = self.pending.pop(i)
                self.approved.append(skill)
                return skill
        return None

    def reject(self, skill_name: str, reason: str = "") -> Optional[dict]:
        """Reject a skill in the queue."""
        for i, skill in enumerate(self.pending):
            if skill.get("name") == skill_name:
                skill = self.pending.pop(i)
                skill["rejection_reason"] = reason
                self.rejected.append(skill)
                return skill
        return None

    def get_pending(self) -> list[dict]:
        """Get all pending skills."""
        return self.pending.copy()

    def get_status(self) -> dict:
        """Get queue status."""
        return {
            "pending": len(self.pending),
            "approved": len(self.approved),
            "rejected": len(self.rejected)
        }
