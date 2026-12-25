"""Restore the original public service catalogue.

Revision ID: i6d7e8f9a0b1
Revises: h5c6d7e8f9a0
"""

from datetime import datetime, timezone

import sqlalchemy as sa
from alembic import op

revision = "i6d7e8f9a0b1"
down_revision = "h5c6d7e8f9a0"
branch_labels = None
depends_on = None


DEFAULT_SERVICES = (
    (
        "Digital & Colour Printing",
        "digital-colour-printing",
        "Get documents, assignments, project reports, presentations, and other files printed at the shop.",
    ),
    (
        "Stationery Essentials",
        "stationery-essentials",
        "Find everyday stationery for academic work, office tasks, and personal use in one convenient place.",
    ),
    (
        "Online Form Assistance",
        "online-form-assistance",
        "Get practical help navigating online applications and preparing the digital files required for form submission.",
    ),
    (
        "Bulk Orders & Finishing",
        "bulk-orders-finishing",
        "Discuss larger printing requirements for institutions, offices, events, and other group or business needs.",
    ),
    (
        "Aadhaar Services",
        "aadhaar-services",
        "Get guidance with Aadhaar-related online requests and help preparing the information and documents needed for the process.",
    ),
    (
        "PAN Card Services",
        "pan-card-services",
        "Get help understanding PAN application processes and preparing details for new applications, corrections, or reprint requests.",
    ),
    (
        "Voter Card Services",
        "voter-card-services",
        "Get assistance navigating voter registration and voter detail update processes through the relevant official services.",
    ),
    (
        "PVC Card Printing",
        "pvc-card-printing",
        "Ask about durable PVC card printing for eligible customer-provided designs and documents.",
    ),
    (
        "Lamination",
        "lamination",
        "Protect frequently handled documents and other suitable printed materials with available lamination options.",
    ),
    (
        "Driving Licence Assistance",
        "driving-licence-assistance",
        "Get help understanding learner and driving licence application or renewal processes and preparing the required details.",
    ),
    (
        "Insurance Assistance",
        "insurance-assistance",
        "Ask about available insurance-related services and get help understanding the documentation required for supported processes.",
    ),
    (
        "Income Tax Return Filing",
        "income-tax-return-filing",
        "Get assistance organising tax-related information and working through the online income tax return filing process.",
    ),
    (
        "Money Transfer",
        "money-transfer",
        "Ask at the shop counter about available domestic money transfer services and the requirements for completing a transaction.",
    ),
    (
        "Canara Bank Account Opening",
        "canara-bank-account-opening",
        "Get guidance with the account opening process and help preparing the information and KYC documents requested by the bank.",
    ),
    (
        "Flight & Train Ticket Booking",
        "flight-train-ticket-booking",
        "Get assistance checking travel options and working through flight or train ticket bookings, including Tatkal enquiries.",
    ),
    (
        "Aadhaar-Enabled Money Transfer",
        "aadhaar-enabled-money-transfer",
        "Ask about available Aadhaar-enabled banking services and the requirements for eligible Aadhaar-linked transactions.",
    ),
)


def upgrade():
    connection = op.get_bind()

    services = sa.table(
        "business_services",
        sa.column("name", sa.String()),
        sa.column("slug", sa.String()),
        sa.column("description", sa.Text()),
        sa.column("price_label", sa.String()),
        sa.column("required_documents", sa.Text()),
        sa.column("image_path", sa.String()),
        sa.column("is_active", sa.Boolean()),
        sa.column("display_order", sa.Integer()),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )

    existing_rows = connection.execute(
        sa.select(
            services.c.slug,
            services.c.name,
            services.c.display_order,
        )
    ).all()

    existing_slugs = {row.slug for row in existing_rows}
    existing_names = {row.name.casefold() for row in existing_rows}

    next_order = (
        max(
            (row.display_order or 0 for row in existing_rows),
            default=0,
        )
        + 1
    )

    now = datetime.now(timezone.utc)

    for default_order, (name, slug, description) in enumerate(
        DEFAULT_SERVICES,
        start=1,
    ):
        if slug in existing_slugs or name.casefold() in existing_names:
            continue

        display_order = default_order if not existing_rows else next_order

        connection.execute(
            services.insert().values(
                name=name,
                slug=slug,
                description=description,
                price_label=None,
                required_documents=None,
                image_path=None,
                is_active=True,
                display_order=display_order,
                created_at=now,
                updated_at=now,
            )
        )

        existing_slugs.add(slug)
        existing_names.add(name.casefold())

        if existing_rows:
            next_order += 1


def downgrade():
    pass
