from decimal import Decimal
from flask import current_app

from .pricing import (
    calculate_selected_pages,
    calculate_print_price
)


def prepare_print_order_data(
    order_number,
    customer_name,
    customer_phone,
    total_pages,
    print_type="bw",
    sides="single",
    paper_size=None,
    copies=1,
    page_selection="all",
    page_range_start=None,
    page_range_end=None,
    customer_email=None,
    instructions=None
):
    order_number = str(order_number).strip()
    customer_name = str(customer_name).strip()
    customer_phone = str(customer_phone).strip()

    if not order_number:
        raise ValueError("Order number is required.")

    if not customer_name:
        raise ValueError("Customer name is required.")

    if not customer_phone:
        raise ValueError("Customer phone number is required.")

    if len(customer_name) > 150:
        raise ValueError("Customer name is too long.")

    if len(customer_phone) > 20:
        raise ValueError("Customer phone number is too long.")

    if customer_email:
        customer_email = str(customer_email).strip().lower()

        if len(customer_email) > 255:
            raise ValueError("Email address is too long.")

    if instructions is not None:
        instructions = str(instructions).strip()

        if len(instructions) > 5000:
            raise ValueError("Instructions are too long.")

    print_type = str(print_type).strip().lower()

    if print_type not in {"bw", "color"}:
        raise ValueError("Invalid printing type.")

    sides = str(sides).strip().lower()

    allowed_sides = {
        value.lower()
        for value in current_app.config["PRINT_SIDES"]
    }

    if sides not in allowed_sides:
        raise ValueError("Invalid printing side selection.")

    paper_size = paper_size or current_app.config["DEFAULT_PAPER_SIZE"]
    paper_size = str(paper_size).strip()

    allowed_paper_sizes = {
        value.lower(): value
        for value in current_app.config["PAPER_SIZES"]
    }

    if paper_size.lower() not in allowed_paper_sizes:
        raise ValueError("Invalid paper size.")

    paper_size = allowed_paper_sizes[paper_size.lower()]

    selected_pages = calculate_selected_pages(
        total_pages=total_pages,
        page_selection=page_selection,
        page_range_start=page_range_start,
        page_range_end=page_range_end
    )

    total_amount = calculate_print_price(
        page_count=selected_pages,
        copies=copies,
        print_type=print_type
    )

    if page_selection == "all":
        page_range_start = None
        page_range_end = None
    else:
        page_selection = "range"

    return {
        "order_number": order_number,
        "customer_name": customer_name,
        "customer_phone": customer_phone,
        "customer_email": customer_email or None,
        "print_type": print_type,
        "sides": sides,
        "paper_size": paper_size,
        "copies": copies,
        "page_count": selected_pages,
        "page_selection": page_selection,
        "page_range_start": page_range_start,
        "page_range_end": page_range_end,
        "instructions": instructions or None,
        "subtotal": total_amount,
        "total_amount": total_amount
    }
