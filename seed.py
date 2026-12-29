from app import create_app
from app.extensions import db
from app.models.business import BusinessService, WebsiteSetting
from sqlalchemy import select


app = create_app()

DEFAULT_SERVICES = [
    ("digital-colour-printing", "Digital & Colour Printing", "printer", "Black-and-white and colour printing\nBring your document to the shop\nConfirm quantity and pricing before printing"),
    ("stationery-essentials", "Stationery Essentials", "store", "Notebooks, pens, pencils, and paper\nFiles, folders, and desk essentials\nAsk about item availability and orders"),
    ("online-form-assistance", "Online Form Assistance", "grid", "Online application and portal assistance\nDocument scanning and file preparation\nReview entered details before submission"),
    ("bulk-orders-finishing", "Bulk Orders & Finishing", "chat", "Bulk document and print orders\nLamination and finishing requirements\nDiscuss specifications before confirming"),
    ("aadhaar-services", "Aadhaar Services", "aadhaar", "Assistance understanding available requests\nHelp organising the required documents\nProcess depends on official eligibility and rules"),
    ("pan-card-services", "PAN Card Services", "pan", "New PAN application guidance\nCorrection and reprint assistance\nDocument and application detail preparation"),
    ("voter-card-services", "Voter Card Services", "voter", "New voter registration guidance\nCorrection and detail update assistance\nHelp preparing application information"),
    ("pvc-card-printing", "PVC Card Printing", "pvc", "PVC card print assistance\nCheck size and layout before printing\nReproduction subject to applicable permissions"),
    ("lamination", "Lamination", "lamination", "Lamination for suitable documents\nPouch and other available formats\nCheck document size before the order"),
    ("driving-licence-assistance", "Driving Licence Assistance", "driving", "Learner and driving licence guidance\nApplication and renewal assistance\nTests and approval remain with the authority"),
    ("insurance-assistance", "Insurance Assistance", "insurance", "Information about available services\nDocumentation and form assistance\nCoverage and approval depend on the insurer"),
    ("income-tax-return-filing", "Income Tax Return Filing", "itr", "Help organising relevant documents\nGuidance through the online filing process\nReview information before final submission"),
    ("money-transfer", "Money Transfer", "money", "Assistance with available transfer services\nInformation about transaction requirements\nProvider limits and verification may apply"),
    ("canara-bank-account-opening", "Canara Bank Account Opening", "bank", "Account opening process guidance\nHelp organising KYC documents\nFinal approval depends on bank verification"),
    ("flight-train-ticket-booking", "Flight & Train Ticket Booking", "ticket", "Flight and train booking assistance\nHelp entering passenger and travel details\nFares and availability depend on the provider"),
    ("aadhaar-enabled-money-transfer", "Aadhaar Enabled Money Transfer", "aadhaarMoney", "Guidance about available AEPS services\nAadhaar-based authentication may be required\nProvider limits and service availability apply"),
]


def seed():
    added = 0
    for order, (slug, name, icon, highlights) in enumerate(DEFAULT_SERVICES):
        service = db.session.scalar(
            select(BusinessService).where(BusinessService.slug == slug)
        )
        if service is None:
            service = BusinessService(
                name=name,
                slug=slug,
                icon=icon,
                highlights=highlights,
                display_order=order,
                is_active=True,
            )
            db.session.add(service)
            added += 1
        elif not service.icon or service.icon == "grid":
            service.icon = icon

    for key, value in {
        "shop_name": "SRI Printers",
        "hero_title": "One place for all your",
        "hero_subtitle": "Fast document printing, curated stationery essentials, and guided online form assistance.",
        "footer_text": "Your neighbourhood destination for printing, stationery and essential online services.",
        "google_reviews_widget_id": "",
    }.items():
        if db.session.get(WebsiteSetting, key) is None:
            db.session.add(WebsiteSetting(key=key, value=value))

    db.session.commit()
    print(f"Seed complete. Added {added} services.")


if __name__ == "__main__":
    with app.app_context():
        seed()
