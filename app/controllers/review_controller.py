from fastapi import APIRouter, Depends, Query, Response, status

from app.dependencies import get_review_service
from app.schemas.review_schema import (
    ReviewCreate, ReviewPatch, ReviewResponse, ReviewUpdate, ReviewWithCourseworkResponse,
)
from app.services.review_service import ReviewService

router = APIRouter(prefix="/reviews", tags=["Проверки"])


@router.get("/", response_model=list[ReviewWithCourseworkResponse | ReviewResponse],
            summary="Журнал проверок")
def list_reviews(coursework_id: int | None = Query(None, gt=0),
                 with_coursework: bool = False,
                 service: ReviewService = Depends(get_review_service)):
    rows = service.list_reviews(coursework_id, with_coursework)
    schema = ReviewWithCourseworkResponse if with_coursework else ReviewResponse
    return [schema.model_validate(row) for row in rows]


@router.get("/{review_id}", response_model=ReviewResponse, summary="Проверка по id")
def get_review(review_id: int, service: ReviewService = Depends(get_review_service)):
    return service.get_review(review_id)


@router.post("/", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED,
             summary="Записать результат проверки версии")
def create_review(payload: ReviewCreate, service: ReviewService = Depends(get_review_service)):
    return service.create_review(payload)


@router.put("/{review_id}", response_model=ReviewResponse, summary="Заменить результат целиком")
def update_review(review_id: int, payload: ReviewUpdate,
                  service: ReviewService = Depends(get_review_service)):
    return service.update_review(review_id, payload)


@router.patch("/{review_id}", response_model=ReviewResponse, summary="Изменить отдельные поля")
def patch_review(review_id: int, payload: ReviewPatch,
                 service: ReviewService = Depends(get_review_service)):
    return service.patch_review(review_id, payload)


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить проверку")
def delete_review(review_id: int, service: ReviewService = Depends(get_review_service)):
    service.delete_review(review_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
