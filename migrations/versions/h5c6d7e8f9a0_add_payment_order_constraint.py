"""Add payment order exclusivity constraint.

Revision ID: h5c6d7e8f9a0
Revises: a8e6030ffdb1
"""

from alembic import op


revision = "h5c6d7e8f9a0"
down_revision = "a8e6030ffdb1"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("payments") as batch_op:
        batch_op.create_check_constraint(
            "ck_payment_exactly_one_order",
            "(print_order_id IS NOT NULL) <> (shop_order_id IS NOT NULL)",
        )


def downgrade():
    with op.batch_alter_table("payments") as batch_op:
        batch_op.drop_constraint(
            "ck_payment_exactly_one_order",
            type_="check",
        )
