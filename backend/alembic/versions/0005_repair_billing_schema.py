"""repair billing schema drift (missing columns / old billing_payment)

Revision ID: 0005
Revises: 0004
Create Date: 2026-07-07
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE company_subscription "
        "ADD COLUMN IF NOT EXISTS plan VARCHAR(32) NOT NULL DEFAULT 'trial'"
    )
    op.execute(
        "ALTER TABLE company_subscription "
        "ADD COLUMN IF NOT EXISTS ai_requests_this_month INTEGER NOT NULL DEFAULT 0"
    )
    op.execute(
        "ALTER TABLE company_subscription "
        "ADD COLUMN IF NOT EXISTS ai_requests_month_key VARCHAR(7)"
    )

    # Старая billing_payment могла иметь другую схему — пересоздаём, если нет plan
    conn = op.get_bind()
    cols = conn.execute(
        sa.text(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name = 'billing_payment'"
        )
    ).fetchall()
    col_names = {row[0] for row in cols}

    if "plan" not in col_names:
        op.execute("DROP INDEX IF EXISTS ix_billing_payment_company_id")
        op.execute("ALTER TABLE IF EXISTS billing_payment RENAME TO billing_payment_legacy")
        op.create_table(
            "billing_payment",
            sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
            sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
            sa.Column("yookassa_payment_id", sa.String(64), nullable=True, unique=True),
            sa.Column("idempotency_key", sa.String(64), nullable=False, unique=True),
            sa.Column("plan", sa.String(32), nullable=False),
            sa.Column("amount", sa.Integer(), nullable=False),
            sa.Column("currency", sa.String(3), nullable=False, server_default="RUB"),
            sa.Column("status", sa.String(32), nullable=False, server_default="pending"),
            sa.Column("confirmation_url", sa.Text(), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.text("now()"),
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.text("now()"),
            ),
            sa.ForeignKeyConstraint(["company_id"], ["company.id"], ondelete="CASCADE"),
        )
        op.create_index("ix_billing_payment_company_id", "billing_payment", ["company_id"])


def downgrade() -> None:
    op.drop_column("company_subscription", "ai_requests_month_key")
    op.drop_column("company_subscription", "ai_requests_this_month")
    op.drop_column("company_subscription", "plan")
