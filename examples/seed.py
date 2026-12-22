from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import Coursework, Student


def seed(session: Session) -> Coursework:
    student = session.scalar(select(Student).where(Student.code == "DEMO-01"))
    if student is None:
        student = Student(code="DEMO-01", group_name="Учебная группа")
        session.add(student)
        session.flush()
    title = "Проектирование электронного журнала"
    work = session.scalar(select(Coursework).where(
        Coursework.student_id == student.id, Coursework.title == title
    ))
    if work is None:
        work = Coursework(student_id=student.id, title=title,
                          discipline="Информационные системы", threshold=30)
        session.add(work)
        session.flush()
    return work


if __name__ == "__main__":
    with SessionLocal.begin() as session:
        work = seed(session)
        print(f"coursework_id={work.id}, threshold={work.threshold}%, {work.title}")
