"""Add shop order delivery route metadata

Revision ID: c8f1a2b3d4e5
Revises: ae2ae9bc34b6
Create Date: 2026-12-16
"""

from alembic import op
import sqlalchemy as sa


revision = "c8f1a2b3d4e5"
down_revision = "ae2ae9bc34b6"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("shop_orders", schema=None) as batch_op:
        batch_op.add_column(sa.Column("delivery_latitude", sa.Numeric(10, 7), nullable=True))
        batch_op.add_column(sa.Column("delivery_longitude", sa.Numeric(10, 7), nullable=True))
        batch_op.add_column(sa.Column("road_distance_km", sa.Numeric(8, 2), nullable=True))
        batch_op.add_column(sa.Column("estimated_duration_seconds", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("routing_provider", sa.String(20), nullable=True))


def downgrade():
    with op.batch_alter_table("shop_orders", schema=None) as batch_op:
        batch_op.drop_column("routing_provider")
        batch_op.drop_column("estimated_duration_seconds")
        batch_op.drop_column("road_distance_km")
        batch_op.drop_column("delivery_longitude")
        batch_op.drop_column("delivery_latitude")
