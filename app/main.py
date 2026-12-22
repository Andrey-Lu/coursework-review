from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.controllers import review_controller
from app.services.review_service import ReviewConflictError, ReviewNotFoundError, ReviewRuleError

app = FastAPI(title="Журнал проверки курсовых работ")
app.include_router(review_controller.router)


@app.exception_handler(ReviewNotFoundError)
async def not_found(request: Request, exc: ReviewNotFoundError):
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})


@app.exception_handler(ReviewConflictError)
async def conflict(request: Request, exc: ReviewConflictError):
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(exc)})


@app.exception_handler(ReviewRuleError)
async def invalid_decision(request: Request, exc: ReviewRuleError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})
