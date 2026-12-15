"""Metadata for the final browser document, not the POST /v1 envelope."""
import json
import logging
import os

DOCUMENT = """
const nav = performance.getEntriesByType('navigation')[0];
const type = document.contentType || '';
const pre = document.querySelector('body > pre:only-of-type');
return [nav?.responseStatus || 0, type,
        arguments[0] && (type === 'application/json' || type.endsWith('+json'))
        ? (pre?.textContent ?? document.body?.textContent) : null];
"""


def reject_constant(value):
    raise ValueError("Non-JSON constant")


# Only emit fixed labels. Never include free-form values, identifiers or URLs.
def error_category(data):
    if not isinstance(data, dict):
        return "unknown"
    labels = []
    for field in ("code", "error", "message", "detail", "status"):
        value = data.get(field)
        if not isinstance(value, str):
            continue
        label = " ".join(value.lower().replace("_", " ").replace("-", " ").split())
        # Check all fields before accepting a generic denial from an earlier field.
        if label.rstrip(".!").strip() in ("invalid token", "token invalid", "token is invalid"):
            return "invalid_token"
        labels.append(label)

    fallback = "unknown"
    for label in labels:
        for phrase, category in (
            ("invalid signature", "invalid_signature"),
            ("invalid request", "invalid_request"),
            ("expired", "expired"),
            ("unauthorized", "authentication"),
            ("unauthenticated", "authentication"),
            ("login required", "authentication"),
            ("too many requests", "rate_limit"),
            ("rate limit", "rate_limit"),
            ("access denied", "denied"),
            ("forbidden", "denied"),
            ("maintenance", "maintenance"),
        ):
            if phrase in label:
                if category == "denied":
                    fallback = "denied"
                    continue
                return category
    return fallback


def read_document(driver, cookies_only):
    status, mime, text = driver.execute_script(DOCUMENT, not cookies_only)
    if not isinstance(status, int) or not 100 <= status <= 599:
        status = 0
    if cookies_only:
        logging.info("Document status=%d cookies only", status)
        return status, None, None

    if text is not None:
        try:
            data = json.loads(text, parse_constant=reject_constant)
        except (ValueError, RecursionError):
            logging.warning("Invalid JSON document status=%d", status)
            return status, {"Content-Type": "text/plain"}, text
        if status >= 400 and os.getenv("LOG_ERROR_CATEGORY", "").lower() == "true":
            logging.info("Document status=%d format=json category=%s", status, error_category(data))
        else:
            logging.info("Document status=%d format=json", status)
        return status, {"Content-Type": mime}, text

    logging.info("Document status=%d format=dom", status)
    return status, {"Content-Type": "text/html"}, driver.page_source
