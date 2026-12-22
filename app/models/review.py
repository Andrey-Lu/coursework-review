from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.coursework import Coursework


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        UniqueConstraint("coursework_id", "version", name="uq_review_version"),
        CheckConstraint("version > 0", name="ck_version"),
        CheckConstraint("similarity BETWEEN 0 AND 100", name="ck_similarity"),
        CheckConstraint("length(trim(feedback)) > 0", name="ck_feedback"),
        CheckConstraint(
            "(decision = 'admit' AND grade IS NOT NULL AND grade BETWEEN 3 AND 5 "
            "AND due_date IS NULL) OR (decision = 'revise' AND grade IS NULL "
            "AND due_date IS NOT NULL)", name="ck_decision",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    coursework_id: Mapped[int] = mapped_column(ForeignKey("courseworks.id"))
    version: Mapped[int]
    similarity: Mapped[int]
    detailed_check: Mapped[bool]
    decision: Mapped[str] = mapped_column(String(10))
    grade: Mapped[int | None]
    due_date: Mapped[date | None]
    feedback: Mapped[str] = mapped_column(String(1000))
    coursework: Mapped["Coursework"] = relationship(back_populates="reviews")
