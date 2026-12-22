from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app.models import Review
from app.repositories.review_repository import ReviewRepository
from app.schemas.review_schema import ReviewCreate, ReviewPatch, ReviewUpdate


class ReviewNotFoundError(Exception):
    pass


class ReviewConflictError(Exception):
    pass


class ReviewRuleError(Exception):
    pass


class ReviewService:
    def __init__(self, repo: ReviewRepository):
        self.repo = repo

    def list_reviews(self, coursework_id: int | None = None, with_coursework: bool = False):
        return self.repo.get_all(coursework_id, with_coursework)

    def get_review(self, review_id: int) -> Review:
        review = self.repo.get_by_id(review_id)
        if review is None:
            raise ReviewNotFoundError("Проверка не найдена")
        return review

    def _validate(self, coursework_id: int, data: ReviewUpdate) -> None:
        work = self.repo.get_coursework(coursework_id)
        if work is None:
            raise ReviewNotFoundError("Курсовая работа не найдена")
        if data.decision == "revise":
            if data.grade is not None or data.due_date is None:
                raise ReviewRuleError("При доработке нужен срок, оценка должна быть null")
        else:
            if data.grade is None or data.due_date is not None:
                raise ReviewRuleError("Для допуска нужна оценка и due_date = null")
            if data.similarity > work.threshold and not data.detailed_check:
                raise ReviewRuleError("Превышен порог. Нужна детальная проверка совпадений")

    def create_review(self, data: ReviewCreate) -> Review:
        self._validate(data.coursework_id, data)
        message = "Проверка этой версии уже зарегистрирована"
        if self.repo.get_by_version(data.coursework_id, data.version):
            raise ReviewConflictError(message)
        review = Review(**data.model_dump())
        self.repo.add(review)
        try:
            self.repo.session.commit()
        except IntegrityError as exc:
            self.repo.session.rollback()
            if self.repo.get_by_version(data.coursework_id, data.version):
                raise ReviewConflictError(message) from exc
            raise
        return review

    def _replace(self, review: Review, data: ReviewUpdate) -> Review:
        self._validate(review.coursework_id, data)
        self.repo.update(review, **data.model_dump())
        self.repo.session.commit()
        return review

    def update_review(self, review_id: int, data: ReviewUpdate) -> Review:
        return self._replace(self.get_review(review_id), data)

    def patch_review(self, review_id: int, data: ReviewPatch) -> Review:
        review = self.get_review(review_id)
        changes = data.model_dump(exclude_unset=True)
        if not changes:
            raise ReviewRuleError("Укажите хотя бы одно изменение")
        current = {name: getattr(review, name) for name in ReviewUpdate.model_fields}
        try:
            merged = ReviewUpdate.model_validate(current | changes)
        except ValidationError as exc:
            raise ReviewRuleError("Недопустимое значение обязательного поля") from exc
        return self._replace(review, merged)

    def delete_review(self, review_id: int) -> None:
        self.repo.delete(self.get_review(review_id))
        self.repo.session.commit()
