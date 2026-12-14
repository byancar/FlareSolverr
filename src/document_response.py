"""Metadata for the final browser document, not the POST /v1 envelope."""
import json
import logging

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


def read_document(driver, cookies_only):
    status, mime, text = driver.execute_script(DOCUMENT, not cookies_only)
    if not isinstance(status, int) or not 100 <= status <= 599:
        status = 0
    if cookies_only:
        logging.info("Document status=%d cookies only", status)
        return status, None, None

    if text is not None:
        try:
            json.loads(text, parse_constant=reject_constant)
        except (ValueError, RecursionError):
            logging.warning("Invalid JSON document status=%d", status)
            return status, {"Content-Type": "text/plain"}, text
        logging.info("Document status=%d format=json", status)
        return status, {"Content-Type": mime}, text

    logging.info("Document status=%d format=dom", status)
    return status, {"Content-Type": "text/html"}, driver.page_source
