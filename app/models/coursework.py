from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.student import Student
    from app.models.review import Review


class Coursework(Base):
    __tablename__ = "courseworks"
    __table_args__ = (
        CheckConstraint("threshold BETWEEN 0 AND 100", name="ck_threshold"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    title: Mapped[str] = mapped_column(String(250))
    discipline: Mapped[str] = mapped_column(String(120))
    threshold: Mapped[int]
    student: Mapped["Student"] = relationship(back_populates="works")
    reviews: Mapped[list["Review"]] = relationship(back_populates="coursework")
