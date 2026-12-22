from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Coursework, Review


class ReviewRepository:
    """Сессией и транзакцией управляет вызывающий код."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, review_id: int) -> Review | None:
        return self.session.get(Review, review_id)

    def get_coursework(self, coursework_id: int) -> Coursework | None:
        return self.session.get(Coursework, coursework_id)

    def get_by_version(self, coursework_id: int, version: int) -> Review | None:
        stmt = select(Review).where(
            Review.coursework_id == coursework_id, Review.version == version
        )
        return self.session.scalar(stmt)

    def get_all(self, coursework_id: int | None = None,
                with_coursework: bool = False) -> list[Review]:
        stmt = select(Review).order_by(Review.coursework_id, Review.version)
        if coursework_id is not None:
            stmt = stmt.where(Review.coursework_id == coursework_id)
        if with_coursework:
            stmt = stmt.options(selectinload(Review.coursework))
        return list(self.session.scalars(stmt))

    def add(self, review: Review) -> None:
        self.session.add(review)

    def update(self, review: Review, *, similarity: int, detailed_check: bool,
               decision: str, grade: int | None, due_date: date | None, feedback: str) -> None:
        review.similarity = similarity
        review.detailed_check = detailed_check
        review.decision = decision
        review.grade = grade
        review.due_date = due_date
        review.feedback = feedback

    def delete(self, review: Review) -> None:
        self.session.delete(review)
