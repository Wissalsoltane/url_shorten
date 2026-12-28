from urllib.parse import urlparse


def validate_http_url(value: str) -> str:
    """Validate that a value is a well-formed HTTP/HTTPS URL.

    The function performs strict, basic checks without making any network
    requests. It returns the cleaned URL string on success or raises
    ValueError with a user-friendly message on failure.
    """
    if value is None:
        raise ValueError("Invalid URL")

    if not isinstance(value, str):
        raise ValueError("Invalid URL")

    url = value.strip()
    if not url:
        raise ValueError("Invalid URL")

    parsed = urlparse(url)

    # Only allow http and https schemes.
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Invalid URL")

    # A valid absolute URL must include a network location (domain/host).
    if not parsed.netloc:
        raise ValueError("Invalid URL")

    # Disallow spaces which usually indicate a malformed URL.
    if " " in url:
        raise ValueError("Invalid URL")

    # Basic host sanity check: require a dot for domains or allow localhost.
    host = parsed.hostname or ""
    if host != "localhost" and "." not in host:
        raise ValueError("Invalid URL")

    return url
