"""Add database-backed admin login attempt tracking

Revision ID: e2f3a4b5c6d7
Revises: d1e2f3a4b5c6
Create Date: 2026-12-17
"""

from alembic import op
import sqlalchemy as sa


revision = "e2f3a4b5c6d7"
down_revision = "d1e2f3a4b5c6"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "admin_login_attempts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ip_address", sa.String(45), nullable=False),
        sa.Column("attempted_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_admin_login_attempts_ip_address", "admin_login_attempts", ["ip_address"])
    op.create_index("ix_admin_login_attempts_attempted_at", "admin_login_attempts", ["attempted_at"])


def downgrade():
    op.drop_table("admin_login_attempts")
