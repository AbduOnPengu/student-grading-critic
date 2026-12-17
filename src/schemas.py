"""Strict Pydantic models for grading and critic review (Pydantic v2).

Install: pip install pydantic
"""
from __future__ import annotations

from enum import Enum
from typing import List

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class CriterionScore(StrictModel):
    criterion: str = Field(min_length=1)
    score: float = Field(ge=0)
    max_score: float = Field(gt=0)
    justification: str = Field(min_length=1)

    @model_validator(mode="after")
    def score_within_max(self) -> "CriterionScore":
        if self.score > self.max_score:
            raise ValueError(
                f"score {self.score} exceeds max_score {self.max_score} "
                f"for criterion '{self.criterion}'"
            )
        return self


class GraderEvaluation(StrictModel):
    student_id: str = Field(min_length=1)
    criteria: List[CriterionScore] = Field(min_length=1)
    total: float = Field(ge=0, le=10)
    feedback: str = Field(min_length=1)
    flags: List[str] = Field(default_factory=list)
    needs_human_review: bool = False

    @model_validator(mode="after")
    def total_matches_and_escalates(self) -> "GraderEvaluation":
        computed = sum(c.score for c in self.criteria)
        if abs(computed - self.total) > 1e-9:
            raise ValueError(f"total {self.total} != sum of criteria {computed}")
        if (self.total < 5 or self.flags) and not self.needs_human_review:
            raise ValueError(
                "needs_human_review must be True when total < 5 or any flag is set"
            )
        return self


class Verdict(str, Enum):
    PASS = "PASS"
    ITERATE = "ITERATE"


class Severity(str, Enum):
    CRITICAL = "CRITICAL"
    MAJOR = "MAJOR"
    MINOR = "MINOR"


class Finding(StrictModel):
    severity: Severity
    description: str = Field(min_length=1)
    evidence: str = Field(min_length=1)
    correction: str = ""


class CriticReview(StrictModel):
    student_id: str = Field(min_length=1)
    verdict: Verdict
    findings: List[Finding] = Field(default_factory=list)

    @model_validator(mode="after")
    def verdict_consistent(self) -> "CriticReview":
        blocking = any(f.severity in (Severity.CRITICAL, Severity.MAJOR) for f in self.findings)
        if blocking and self.verdict is Verdict.PASS:
            raise ValueError("verdict cannot be PASS when CRITICAL or MAJOR findings exist")
        if self.verdict is Verdict.ITERATE and not any(f.correction for f in self.findings):
            raise ValueError("ITERATE requires at least one finding with a correction")
        return self
