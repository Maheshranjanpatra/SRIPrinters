from flask import render_template

ERROR_PAGES = {
    400: {
        "label": "Request notice",
        "heading": "Something isn't right",
        "description": "We couldn't understand the request. Check the information and try again.",
        "tip": "Check for missing information or an incorrect page address.",
        "kind": "request",
        "retry": False,
    },
    401: {
        "label": "Authentication required",
        "heading": "This link needs attention",
        "description": "This page needs a valid access link. Return to where you started and try again.",
        "tip": "Some private links are available only in the browser where they were created.",
        "kind": "access",
        "retry": False,
    },
    403: {
        "label": "Access restricted",
        "heading": "You can't access this page",
        "description": "You don't have permission to view this page.",
        "tip": "Contact SRI Printers if you believe you should have access.",
        "kind": "access",
        "retry": False,
    },
    404: {
        "label": "Missing page",
        "heading": "Page not found",
        "description": "The page may have moved, been renamed, or no longer exists.",
        "tip": "Check the address or return to the homepage.",
        "kind": "request",
        "retry": False,
    },
    405: {
        "label": "Request not supported",
        "heading": "This action isn't allowed",
        "description": "This page doesn't support the action you tried to perform.",
        "tip": "Return to the previous page and use its available options.",
        "kind": "request",
        "retry": False,
    },
    413: {
        "label": "Upload limit reached",
        "heading": "Your request is too large",
        "description": "The submitted request exceeds the upload limit for SRI Printers.",
        "tip": "Use a smaller image or submit a smaller request.",
        "kind": "upload",
        "retry": False,
    },
    429: {
        "label": "Request limit reached",
        "heading": "Slow down a little",
        "description": "Too many requests were received in a short time.",
        "tip": "Wait a moment before trying again.",
        "kind": "request",
        "retry": True,
        "cooldown": 15,
    },
    500: {
        "label": "Server error",
        "heading": "Something went wrong",
        "description": "An unexpected problem occurred on our side. Please try again in a moment.",
        "tip": "Your information has not necessarily been saved. Check before submitting again.",
        "kind": "server",
        "retry": True,
    },
    502: {
        "label": "Connection issue",
        "heading": "A service didn't respond correctly",
        "description": "A temporary connection problem prevented us from completing your request.",
        "tip": "Please try again shortly.",
        "kind": "server",
        "retry": True,
    },
    503: {
        "label": "Temporarily unavailable",
        "heading": "We'll be back soon",
        "description": "SRI Printers is temporarily unavailable.",
        "tip": "Please try again after some time.",
        "kind": "server",
        "retry": True,
    },
    504: {
        "label": "Request timed out",
        "heading": "That took too long",
        "description": "The request took longer than expected and could not be completed.",
        "tip": "Check your connection and try again.",
        "kind": "server",
        "retry": True,
    },
}


def register_error_handlers(app):
    for status_code in ERROR_PAGES:

        def handle_error(error, code=status_code):
            page = {
                **ERROR_PAGES[code],
                "code": code,
            }
            if code == 503 and getattr(error, "description", None):
                page["description"] = error.description

            return (
                render_template(
                    f"error/{code}.html",
                    error=page,
                    max_upload_mb=app.config.get("MAX_CONTENT_LENGTH_MB"),
                ),
                code,
            )

        app.register_error_handler(status_code, handle_error)
