"""Link purchases to inventory products

Revision ID: f3a4b5c6d7e8
Revises: e2f3a4b5c6d7
Create Date: 2026-12-17
"""

from alembic import op
import sqlalchemy as sa


revision = "f3a4b5c6d7e8"
down_revision = "e2f3a4b5c6d7"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("purchases", schema=None) as batch_op:
        batch_op.add_column(sa.Column("product_id", sa.Integer(), nullable=True))
        batch_op.create_index(
            "ix_purchases_product_id",
            ["product_id"],
            unique=False,
        )
        batch_op.create_foreign_key(
            "fk_purchases_product_id_products",
            "products",
            ["product_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade():
    with op.batch_alter_table("purchases", schema=None) as batch_op:
        batch_op.drop_constraint(
            "fk_purchases_product_id_products",
            type_="foreignkey",
        )
        batch_op.drop_index("ix_purchases_product_id")
        batch_op.drop_column("product_id")
