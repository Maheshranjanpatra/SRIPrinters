from decimal import Decimal, InvalidOperation
from flask import current_app
from app.services.settings import get_numeric_setting


PRINT_TYPES = {"bw", "color"}
PAGE_SELECTIONS = {"all", "range"}


def _to_decimal(value, field_name):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"Invalid {field_name}.")

    if not amount.is_finite():
        raise ValueError(f"Invalid {field_name}.")

    return amount


def calculate_selected_pages(
    total_pages,
    page_selection="all",
    page_range_start=None,
    page_range_end=None
):
    if isinstance(total_pages, bool) or not isinstance(total_pages, int):
        raise ValueError("Total pages must be an integer.")

    if total_pages < 1:
        raise ValueError("The document must contain at least one page.")

    selection = str(page_selection).strip().lower()

    if selection not in PAGE_SELECTIONS:
        raise ValueError("Invalid page selection.")

    if selection == "all":
        return total_pages

    if page_range_start is None or page_range_end is None:
        raise ValueError("Both page range values are required.")

    if isinstance(page_range_start, bool) or not isinstance(page_range_start, int):
        raise ValueError("Starting page must be an integer.")

    if isinstance(page_range_end, bool) or not isinstance(page_range_end, int):
        raise ValueError("Ending page must be an integer.")

    if page_range_start < 1:
        raise ValueError("Starting page must be at least 1.")

    if page_range_end > total_pages:
        raise ValueError("Ending page exceeds the document page count.")

    if page_range_start > page_range_end:
        raise ValueError("Starting page cannot exceed ending page.")

    return page_range_end - page_range_start + 1


def calculate_print_price(
    page_count,
    copies=1,
    print_type="bw"
):
    if isinstance(page_count, bool) or not isinstance(page_count, int):
        raise ValueError("Page count must be an integer.")

    if isinstance(copies, bool) or not isinstance(copies, int):
        raise ValueError("Copies must be an integer.")

    if page_count < 1:
        raise ValueError("Page count must be at least 1.")

    max_copies = current_app.config["MAX_PRINT_COPIES"]

    if copies < 1 or copies > max_copies:
        raise ValueError(
            f"Copies must be between 1 and {max_copies}."
        )

    print_type = str(print_type).strip().lower()

    if print_type not in PRINT_TYPES:
        raise ValueError("Invalid printing type.")

    if print_type == "bw":
        price_per_page = _to_decimal(
            get_numeric_setting(
                "price_bw_per_page",
                current_app.config["PRICE_BW_PER_PAGE"]
            ),
            "black-and-white price"
        )
    else:
        price_per_page = _to_decimal(
            get_numeric_setting(
                "price_color_per_page",
                current_app.config["PRICE_COLOR_PER_PAGE"]
            ),
            "colour printing price"
        )

    if price_per_page < 0:
        raise ValueError("Printing price cannot be negative.")

    total = price_per_page * page_count * copies

    return total.quantize(Decimal("0.01"))
