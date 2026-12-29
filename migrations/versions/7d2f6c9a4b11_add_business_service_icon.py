"""add business service icon

Revision ID: 7d2f6c9a4b11
Revises: e808ebc126d5
Create Date: 2026-12-29
"""

from alembic import op
import sqlalchemy as sa


revision = "7d2f6c9a4b11"
down_revision = "e808ebc126d5"
branch_labels = None
depends_on = None


ICON_BY_SLUG = {
    "digital-colour-printing": "printer",
    "stationery-essentials": "store",
    "online-form-assistance": "grid",
    "bulk-orders-finishing": "chat",
    "aadhaar-services": "aadhaar",
    "pan-card-services": "pan",
    "voter-card-services": "voter",
    "pvc-card-printing": "pvc",
    "lamination": "lamination",
    "driving-licence-assistance": "driving",
    "insurance-assistance": "insurance",
    "income-tax-return-filing": "itr",
    "money-transfer": "money",
    "canara-bank-account-opening": "bank",
    "flight-train-ticket-booking": "ticket",
    "aadhaar-enabled-money-transfer": "aadhaarMoney",
}


def upgrade():
    op.add_column(
        "business_services",
        sa.Column("icon", sa.String(length=40), nullable=False, server_default="grid"),
    )
    business_services = sa.table(
        "business_services",
        sa.column("slug", sa.String()),
        sa.column("icon", sa.String()),
    )
    for slug, icon in ICON_BY_SLUG.items():
        op.execute(
            business_services.update()
            .where(business_services.c.slug == slug)
            .values(icon=icon)
        )
    with op.batch_alter_table("business_services") as batch_op:
        batch_op.alter_column("icon", server_default=None)


def downgrade():
    with op.batch_alter_table("business_services") as batch_op:
        batch_op.drop_column("icon")
