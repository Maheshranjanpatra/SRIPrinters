from sqlalchemy import select

from app.extensions import db
from app.models.business import BusinessService


SERVICE_PRESENTATION = {
    "digital-colour-printing": {
        "icon": "printer",
        "cta_label": "Enquire about printing",
        "highlights": [
            "Black-and-white and colour printing",
            "Bring your document to the shop",
            "Confirm quantity and pricing before printing",
        ],
    },
    "stationery-essentials": {
        "icon": "store",
        "cta_label": "Explore stationery",
        "highlights": [
            "Notebooks, pens, pencils, and paper",
            "Files, folders, and desk essentials",
            "Ask about item availability and orders",
        ],
    },
    "online-form-assistance": {
        "icon": "grid",
        "cta_label": "Request assistance",
        "highlights": [
            "Online application and portal assistance",
            "Document scanning and file preparation",
            "Review entered details before submission",
        ],
    },
    "bulk-orders-finishing": {
        "icon": "chat",
        "cta_label": "Request a quote",
        "highlights": [
            "Bulk document and print orders",
            "Lamination and finishing requirements",
            "Discuss specifications before confirming",
        ],
    },
    "aadhaar-services": {
        "icon": "aadhaar",
        "cta_label": "Get assistance",
        "highlights": [
            "Assistance understanding available requests",
            "Help organising the required documents",
            "Process depends on official eligibility and rules",
        ],
    },
    "pan-card-services": {
        "icon": "pan",
        "cta_label": "Get assistance",
        "highlights": [
            "New PAN application guidance",
            "Correction and reprint assistance",
            "Document and application detail preparation",
        ],
    },
    "voter-card-services": {
        "icon": "voter",
        "cta_label": "Get assistance",
        "highlights": [
            "New voter registration guidance",
            "Correction and detail update assistance",
            "Help preparing application information",
        ],
    },
    "pvc-card-printing": {
        "icon": "pvc",
        "cta_label": "Discuss your requirement",
        "highlights": [
            "PVC card print assistance",
            "Check size and layout before printing",
            "Reproduction subject to applicable permissions",
        ],
    },
    "lamination": {
        "icon": "lamination",
        "cta_label": "Ask about lamination",
        "highlights": [
            "Lamination for suitable documents",
            "Pouch and other available formats",
            "Check document size before the order",
        ],
    },
    "driving-licence-assistance": {
        "icon": "driving",
        "cta_label": "Get assistance",
        "highlights": [
            "Learner and driving licence guidance",
            "Application and renewal assistance",
            "Tests and approval remain with the authority",
        ],
    },
    "insurance-assistance": {
        "icon": "insurance",
        "cta_label": "Ask about insurance",
        "highlights": [
            "Information about available services",
            "Documentation and form assistance",
            "Coverage and approval depend on the insurer",
        ],
    },
    "income-tax-return-filing": {
        "icon": "itr",
        "cta_label": "Get assistance",
        "highlights": [
            "Help organising relevant documents",
            "Guidance through the online filing process",
            "Review information before final submission",
        ],
    },
    "money-transfer": {
        "icon": "money",
        "cta_label": "Enquire at the shop",
        "highlights": [
            "Assistance with available transfer services",
            "Information about transaction requirements",
            "Provider limits and verification may apply",
        ],
    },
    "canara-bank-account-opening": {
        "icon": "bank",
        "cta_label": "Get assistance",
        "highlights": [
            "Account opening process guidance",
            "Help organising KYC documents",
            "Final approval depends on bank verification",
        ],
    },
    "flight-train-ticket-booking": {
        "icon": "ticket",
        "cta_label": "Plan your booking",
        "highlights": [
            "Flight and train booking assistance",
            "Help entering passenger and travel details",
            "Fares and availability depend on the provider",
        ],
    },
    "aadhaar-enabled-money-transfer": {
        "icon": "aadhaarMoney",
        "cta_label": "Enquire at the shop",
        "highlights": [
            "Guidance about available AEPS services",
            "Aadhaar-based authentication may be required",
            "Provider limits and service availability apply",
        ],
    },
}


def get_active_business_services():
    return db.session.scalars(
        select(BusinessService)
        .where(BusinessService.is_active.is_(True))
        .order_by(
            BusinessService.display_order.asc(),
            BusinessService.name.asc(),
        )
    ).all()