"""add service orders

Revision ID: g4b5c6d7e8f9
Revises: f3a4b5c6d7e8
"""

from alembic import op
import sqlalchemy as sa


revision = "g4b5c6d7e8f9"
down_revision = "f3a4b5c6d7e8"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "service_orders",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("order_number", sa.String(length=40), nullable=False),
        sa.Column("service_id", sa.Integer(), nullable=True),
        sa.Column("service_name", sa.String(length=200), nullable=False),
        sa.Column("customer_name", sa.String(length=150), nullable=False),
        sa.Column("customer_phone", sa.String(length=20), nullable=False),
        sa.Column("customer_email", sa.String(length=255), nullable=True),
        sa.Column("request_details", sa.Text(), nullable=False),
        sa.Column("total_amount", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("order_status", sa.String(length=30), nullable=False, server_default="pending"),
        sa.Column("payment_status", sa.String(length=30), nullable=False, server_default="not_required"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["service_id"], ["business_services.id"], ondelete="SET NULL"),
        sa.UniqueConstraint("order_number"),
    )
    op.create_index("ix_service_orders_order_number", "service_orders", ["order_number"])
    op.create_index("ix_service_orders_service_id", "service_orders", ["service_id"])
    op.create_index("ix_service_orders_customer_phone", "service_orders", ["customer_phone"])
    op.create_index("ix_service_orders_order_status", "service_orders", ["order_status"])


def downgrade():
    op.drop_index("ix_service_orders_order_status", table_name="service_orders")
    op.drop_index("ix_service_orders_customer_phone", table_name="service_orders")
    op.drop_index("ix_service_orders_service_id", table_name="service_orders")
    op.drop_index("ix_service_orders_order_number", table_name="service_orders")
    op.drop_table("service_orders")
