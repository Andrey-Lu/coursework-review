from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool

Percent = Annotated[int, Field(ge=0, le=100, strict=True)]
Grade = Annotated[int, Field(ge=3, le=5, strict=True)]
Decision = Literal["admit", "revise"]
Feedback = Annotated[str, Field(min_length=1, max_length=1000)]


class ReviewUpdate(BaseModel):
    """PUT требует все шесть полей, в том числе явно переданный null."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    similarity: Percent
    detailed_check: StrictBool
    decision: Decision
    grade: Grade | None
    due_date: date | None
    feedback: Feedback


class ReviewCreate(ReviewUpdate):
    coursework_id: int = Field(gt=0, strict=True)
    version: int = Field(gt=0, strict=True)


class ReviewPatch(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    similarity: Percent | None = None
    detailed_check: StrictBool | None = None
    decision: Decision | None = None
    grade: Grade | None = None
    due_date: date | None = None
    feedback: Feedback | None = None


class ReviewResponse(ReviewCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class CourseworkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    discipline: str
    threshold: int


class ReviewWithCourseworkResponse(ReviewResponse):
    coursework: CourseworkResponse
