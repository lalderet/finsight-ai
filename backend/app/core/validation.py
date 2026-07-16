"""Shared ticker format validation.

Used both by the CompanyCreate schema (body-supplied ticker) and by
get_company_or_404 (path-param ticker), so a malformed ticker is rejected
consistently regardless of which route it enters through.
"""
import re

# Real tickers are short and alphanumeric, occasionally with a dot/hyphen for
# share classes (e.g. BRK.B). This intentionally rejects whitespace and other
# characters that indicate a company name (or a mangled/URL-encoded value)
# was typed into a ticker field instead of an actual ticker.
TICKER_PATTERN = re.compile(r"^[A-Z0-9]{1,10}([.\-][A-Z0-9]{1,4})?$")


def normalize_and_validate_ticker(raw: str) -> str:
    """Uppercase/strip `raw` and validate it looks like a real ticker.

    Raises ValueError with a user-facing message if invalid.
    """
    ticker = raw.strip().upper()
    if not TICKER_PATTERN.match(ticker):
        raise ValueError(
            f"Invalid ticker '{raw}'. Tickers must be 1-10 alphanumeric characters "
            "(optionally with a single '.' or '-' share-class suffix), e.g. AAPL or BRK.B."
        )
    return ticker
