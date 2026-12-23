import hmac
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from flask import current_app
from itsdangerous import BadSignature, URLSafeTimedSerializer
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image as ReportLabImage
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.services.settings import get_website_setting


def _clean(value):
    return escape(str(value or "-")).replace("\n", "<br/>")


def _money(value):
    amount = Decimal(str(value or 0))
    return f"INR {amount:,.2f}"


def _format_date(value):
    if not value:
        return "-"

    return value.strftime("%d %b %Y, %I:%M %p")


def _invoice_token_serializer():
    return URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"],
        salt="sri-printers-invoice-download",
    )


def create_invoice_access_token(order, payment):
    return _invoice_token_serializer().dumps(
        {
            "order_number": order.order_number,
            "payment_number": payment.payment_number,
        }
    )


def verify_invoice_access_token(token, order_number, payment_number):
    if not token or len(token) > 1000:
        return False

    try:
        max_age = max(
            1,
            int(current_app.config.get("INVOICE_LINK_MAX_AGE_SECONDS", 31536000)),
        )

        payload = _invoice_token_serializer().loads(
            token,
            max_age=max_age,
        )

    except (BadSignature, TypeError, ValueError):
        return False

    if not isinstance(payload, dict):
        return False

    return hmac.compare_digest(
        str(payload.get("order_number", "")),
        str(order_number),
    ) and hmac.compare_digest(
        str(payload.get("payment_number", "")),
        str(payment_number),
    )


def generate_shop_invoice(order, payment):
    buffer = BytesIO()

    shop_name = get_website_setting(
        "shop_name",
        current_app.config.get("SHOP_NAME", "SRI Printers"),
    )
    shop_address = get_website_setting(
        "shop_address",
        current_app.config.get("SHOP_ADDRESS", ""),
    )
    shop_phone = get_website_setting(
        "shop_phone",
        current_app.config.get("SHOP_PHONE", ""),
    )
    shop_email = get_website_setting(
        "shop_email",
        current_app.config.get("SHOP_EMAIL", ""),
    )

    is_store_pickup = (
        getattr(order, "is_store_pickup", False)
        or str(getattr(order, "delivery_address", "")).strip()
        == "In-store pickup at SRI Printers"
    )

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="InvoiceBrand",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=19,
            leading=23,
            textColor=colors.HexColor("#3157D5"),
            spaceAfter=4,
        )
    )

    styles.add(
        ParagraphStyle(
            name="InvoiceTitleRight",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=26,
            alignment=TA_RIGHT,
            textColor=colors.HexColor("#172033"),
        )
    )

    styles.add(
        ParagraphStyle(
            name="InvoiceSmall",
            parent=styles["Normal"],
            fontSize=8.5,
            leading=12,
            textColor=colors.HexColor("#687386"),
        )
    )

    styles.add(
        ParagraphStyle(
            name="InvoiceBody",
            parent=styles["Normal"],
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#172033"),
        )
    )

    styles.add(
        ParagraphStyle(
            name="InvoiceTableHeader",
            parent=styles["InvoiceBody"],
            fontName="Helvetica-Bold",
            textColor=colors.white,
        )
    )

    styles.add(
        ParagraphStyle(
            name="InvoiceSection",
            parent=styles["Heading2"],
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#172033"),
            spaceBefore=8,
            spaceAfter=7,
        )
    )

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=17 * mm,
        bottomMargin=18 * mm,
        title=f"Invoice {order.order_number}",
        author=str(shop_name),
    )

    story = []

    invoice_number = f"INV-{order.order_number}"
    invoice_date = payment.paid_at or payment.verified_at

    brand_markup = (
        f'<font name="Helvetica-Bold" size="19" color="#3157D5">'
        f"{_clean(shop_name)}</font>"
    )

    for detail in (shop_address, shop_phone, shop_email):
        if detail:
            brand_markup += (
                f'<br/><font size="8.5" color="#687386">{_clean(detail)}</font>'
            )

    invoice_markup = (
        '<font name="Helvetica-Bold" size="22" color="#172033">'
        "INVOICE</font>"
        f'<br/><font size="8.5" color="#687386">'
        f"<b>Invoice:</b> {_clean(invoice_number)}</font>"
        f'<br/><font size="8.5" color="#687386">'
        f"<b>Payment date:</b> {_format_date(invoice_date)}</font>"
    )

    styles.add(
        ParagraphStyle(
            name="InvoiceMeta",
            parent=styles["InvoiceBody"],
            alignment=TA_RIGHT,
        )
    )

    brand_cell = Paragraph(brand_markup, styles["InvoiceBody"])

    logo_path = (
        Path(current_app.static_folder) / "images" / "android-chrome-192x192.png"
    )

    if logo_path.is_file():
        brand_logo = ReportLabImage(
            str(logo_path),
            width=20 * mm,
            height=20 * mm,
        )

        brand_cell = Table(
            [
                [
                    brand_logo,
                    Paragraph(brand_markup, styles["InvoiceBody"]),
                ]
            ],
            colWidths=[24 * mm, 81 * mm],
        )

        brand_cell.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )

    header = Table(
        [
            [
                brand_cell,
                Paragraph(invoice_markup, styles["InvoiceMeta"]),
            ]
        ],
        colWidths=[105 * mm, 67 * mm],
    )

    header.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )

    story.extend([header, Spacer(1, 10)])

    customer_location = (
        f"Collection at {shop_name}" if is_store_pickup else order.delivery_address
    )

    customer_details = (
        f"<b>{_clean(order.customer_name)}</b><br/>"
        f"Phone: {_clean(order.customer_phone)}"
    )

    if order.customer_email:
        customer_details += f"<br/>{_clean(order.customer_email)}"

    customer_details += f"<br/>{_clean(customer_location)}"

    customer_data = [
        [
            Paragraph("<b>BILL TO</b>", styles["InvoiceSmall"]),
            Paragraph("<b>ORDER INFORMATION</b>", styles["InvoiceSmall"]),
        ],
        [
            Paragraph(
                customer_details,
                styles["InvoiceBody"],
            ),
            Paragraph(
                f"<b>Order:</b> {_clean(order.order_number)}<br/>"
                f"<b>Order date:</b> {_format_date(order.created_at)}<br/>"
                f"<b>Payment reference:</b> {_clean(payment.payment_number)}<br/>"
                f"<b>Payment status:</b> PAID",
                styles["InvoiceBody"],
            ),
        ],
    ]

    customer_table = Table(
        customer_data,
        colWidths=[86 * mm, 86 * mm],
    )

    customer_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F0F3FA")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#E5E9F0")),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E5E9F0")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    story.extend(
        [
            Paragraph("Order details", styles["InvoiceSection"]),
            customer_table,
            Spacer(1, 14),
        ]
    )

    item_rows = [
        [
            Paragraph("Item", styles["InvoiceTableHeader"]),
            Paragraph("Qty", styles["InvoiceTableHeader"]),
            Paragraph("Unit price", styles["InvoiceTableHeader"]),
            Paragraph("Amount", styles["InvoiceTableHeader"]),
        ]
    ]

    for item in order.items:
        item_rows.append(
            [
                Paragraph(_clean(item.product_name), styles["InvoiceBody"]),
                Paragraph(str(item.quantity), styles["InvoiceBody"]),
                Paragraph(_money(item.unit_price), styles["InvoiceBody"]),
                Paragraph(_money(item.line_total), styles["InvoiceBody"]),
            ]
        )

    items_table = Table(
        item_rows,
        colWidths=[86 * mm, 17 * mm, 34 * mm, 35 * mm],
        repeatRows=1,
        hAlign="LEFT",
    )

    items_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3157D5")),
                ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#E5E9F0")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [colors.white, colors.HexColor("#F7F8FC")],
                ),
            ]
        )
    )

    story.extend([items_table, Spacer(1, 15)])

    summary_rows = [
        ["Subtotal", _money(order.subtotal)],
    ]

    if not is_store_pickup:
        summary_rows.append(
            [
                "Delivery charge",
                _money(order.delivery_charge),
            ]
        )

    total_row_index = len(summary_rows)

    summary_rows.append(
        [
            Paragraph("<b>Total paid</b>", styles["InvoiceBody"]),
            Paragraph(
                f"<b>{_money(order.total_amount)}</b>",
                styles["InvoiceBody"],
            ),
        ]
    )

    summary_table = Table(
        summary_rows,
        colWidths=[137 * mm, 35 * mm],
        hAlign="RIGHT",
    )

    summary_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                (
                    "LINEABOVE",
                    (0, total_row_index),
                    (-1, total_row_index),
                    1,
                    colors.HexColor("#3157D5"),
                ),
                (
                    "BACKGROUND",
                    (0, total_row_index),
                    (-1, total_row_index),
                    colors.HexColor("#F0F3FA"),
                ),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    story.extend(
        [
            summary_table,
            Spacer(1, 22),
            Paragraph(
                "<b>Payment received.</b> This document records the stationery "
                "order and payment details held by SRI Printers.",
                styles["InvoiceBody"],
            ),
            Spacer(1, 6),
            Paragraph(
                "Thank you for shopping with us.",
                styles["InvoiceSmall"],
            ),
        ]
    )

    document.build(story)
    buffer.seek(0)

    return buffer
