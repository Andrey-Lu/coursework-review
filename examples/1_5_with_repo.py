from datetime import date

from app.db.session import SessionLocal
from app.models import Review
from app.repositories.review_repository import ReviewRepository
from examples.seed import seed


def main():
    with SessionLocal.begin() as session:
        work = seed(session)
        repo = ReviewRepository(session)
        version = max((r.version for r in repo.get_all(work.id)), default=0) + 1
        review = Review(coursework_id=work.id, version=version, similarity=38,
                        detailed_check=True, decision="revise", grade=None,
                        due_date=date(2027, 2, 15), feedback="Уточнить источники в главе 2.")
        repo.add(review)
        session.flush()
        key = review.id
        print("CREATE", key, review.decision)
        session.expire_all()
        saved = repo.get_by_id(key)
        assert repo.get_by_version(work.id, version) is saved
        print("READ", saved.coursework.title, saved.version, saved.similarity)
        repo.update(saved, similarity=38, detailed_check=True, decision="admit",
                    grade=4, due_date=None, feedback="Цитаты проверены. Допуск обоснован.")
        session.flush()
        session.expire_all()
        assert repo.get_by_id(key).grade == 4
        print("UPDATE", saved.decision, saved.grade)
        repo.delete(saved)
        session.flush()
        assert repo.get_by_id(key) is None
        print("DELETE", key, "OK")


if __name__ == "__main__":
    main()
