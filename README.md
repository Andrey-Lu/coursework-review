# Журнал проверки курсовых работ

Учебный модуль автоматизации работы преподавателя. Решение относится к конкретной версии курсовой работы. Доля совпадений вводится по данным внешнего отчёта. Итоговое решение принимает преподаватель.

```mermaid
erDiagram
    STUDENTS ||--o{ COURSEWORKS : "выполняет"
    COURSEWORKS ||--o{ REVIEWS : "проверки версий"
    STUDENTS {
        int id PK
        string code UK
        string group_name
    }
    COURSEWORKS {
        int id PK
        int student_id FK
        string title
        string discipline
        int threshold
    }
    REVIEWS {
        int id PK
        int coursework_id FK
        int version
        int similarity
        boolean detailed_check
        string decision
        int grade
        date due_date
        string feedback
    }
```

Сочетание coursework_id и version уникально. Запись об очередной версии создаётся отдельно. При исправлении результата уже проверенной версии её id сохраняется.

В app/db находятся базовый класс, подключение и фабрика сессий. Слой app/models описывает связи SQLAlchemy, а app/repositories/review_repository.py содержит методы доступа к проверкам. Завершение транзакции остаётся за вызывающим кодом. Список с работами загружается через selectinload.

## Установка

Из корня проекта в виртуальном окружении Python 3.13 выполните

```powershell
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m alembic current
python -m alembic check
python -m examples.1_5_with_repo
```

База по умолчанию — SQLite в coursework.db. Демонстрация добавляет условного студента и работу, создаёт проверку, читает её, меняет решение и удаляет только созданную в этом запуске проверку. Справочники остаются. Для публичной демонстрации используйте только учебные данные.
## REST API

[Запуск и примеры запросов](API.md) · [Коллекция для Postman](Reviews.postman_collection.json)

Сервис на FastAPI ведёт журнал решений преподавателя. POST создаёт результат проверки версии. PUT заменяет шесть полей результата, PATCH изменяет выбранные поля. Оба метода проверяют итоговое состояние записи. Версия и идентификатор работы при изменении остаются прежними.
