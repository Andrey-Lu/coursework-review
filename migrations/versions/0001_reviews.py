"""Студенты, курсовые работы и журнал проверок."""
from alembic import op
import sqlalchemy as sa

revision = "0001_reviews"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "students",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("code", sa.String(32), unique=True, nullable=False),
        sa.Column("group_name", sa.String(40), nullable=False),
    )
    op.create_table(
        "courseworks",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("student_id", sa.Integer, sa.ForeignKey("students.id"), nullable=False),
        sa.Column("title", sa.String(250), nullable=False),
        sa.Column("discipline", sa.String(120), nullable=False),
        sa.Column("threshold", sa.Integer, nullable=False),
        sa.CheckConstraint("threshold BETWEEN 0 AND 100", name="ck_threshold"),
    )
    op.create_table(
        "reviews",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("coursework_id", sa.Integer, sa.ForeignKey("courseworks.id"), nullable=False),
        sa.Column("version", sa.Integer, nullable=False),
        sa.Column("similarity", sa.Integer, nullable=False),
        sa.Column("detailed_check", sa.Boolean, nullable=False),
        sa.Column("decision", sa.String(10), nullable=False),
        sa.Column("grade", sa.Integer),
        sa.Column("due_date", sa.Date),
        sa.Column("feedback", sa.String(1000), nullable=False),
        sa.UniqueConstraint("coursework_id", "version", name="uq_review_version"),
        sa.CheckConstraint("version > 0", name="ck_version"),
        sa.CheckConstraint("similarity BETWEEN 0 AND 100", name="ck_similarity"),
        sa.CheckConstraint("length(trim(feedback)) > 0", name="ck_feedback"),
        sa.CheckConstraint(
            "(decision = 'admit' AND grade IS NOT NULL AND grade BETWEEN 3 AND 5 "
            "AND due_date IS NULL) OR (decision = 'revise' AND grade IS NULL "
            "AND due_date IS NOT NULL)", name="ck_decision",
        ),
    )


def downgrade():
    op.drop_table("reviews")
    op.drop_table("courseworks")
    op.drop_table("students")
