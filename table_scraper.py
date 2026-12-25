"""Fetch public HTML pages and extract their structural tables."""

import argparse
import json
import logging
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

LOGGER = logging.getLogger(__name__)
MAX_RESPONSE_BYTES = 5_000_000


def parse_tables(html: str) -> list[dict[str, object]]:
    """Return each HTML table as a list of normalized row dictionaries."""
    if not isinstance(html, str) or not html.strip():
        raise ValueError("HTML input must be a non-empty string.")
    soup = BeautifulSoup(html, "html.parser")
    results = []
    for table_number, table in enumerate(soup.find_all("table"), start=1):
        rows = table.find_all("tr")
        if not rows:
            continue
        header_row = next((row for row in rows if row.find_all("th", recursive=False)), rows[0])
        header_cells = header_row.find_all(["th", "td"], recursive=False)
        if not header_cells:
            continue
        headers = [cell.get_text(" ", strip=True) or f"column_{index}"
                   for index, cell in enumerate(header_cells, start=1)]
        table_rows = []
        for row in rows:
            if row is header_row:
                continue
            cells = row.find_all(["th", "td"], recursive=False)
            if not cells:
                continue
            while len(headers) < len(cells):
                headers.append(f"column_{len(headers) + 1}")
            values = [cell.get_text(" ", strip=True) for cell in cells]
            values.extend([""] * (len(headers) - len(values)))
            record = dict(zip(headers, values))
            if any(record.values()):
                table_rows.append(record)
        results.append({"table_number": table_number, "headers": headers, "rows": table_rows})
    return results


def fetch_html(url: str, timeout: float = 10.0) -> str:
    """Fetch a public HTTP(S) page with bounded time and response size."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL must be a non-empty string.")
    parsed = urlsplit(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("URL must start with http:// or https:// and include a host.")
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("Timeout must be a positive number of seconds.")
    request = Request(url.strip(), headers={"User-Agent": "LocalForgeTableScraper/1.0"})
    try:
        with urlopen(request, timeout=timeout) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            payload = response.read(MAX_RESPONSE_BYTES + 1)
        if len(payload) > MAX_RESPONSE_BYTES:
            raise ValueError("Portal response is larger than the 5 MB safety limit.")
        return payload.decode(charset, errors="replace")
    except HTTPError as error:
        raise RuntimeError(f"Portal returned HTTP {error.code}.") from error
    except URLError as error:
        raise RuntimeError(f"Could not reach the portal: {error.reason}.") from error
    except TimeoutError as error:
        raise RuntimeError("Portal request timed out.") from error


def fetch_tables(url: str, timeout: float = 10.0) -> list[dict[str, object]]:
    return parse_tables(fetch_html(url, timeout=timeout))


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract structural tables from a public HTML page.")
    parser.add_argument("url", help="Public page URL using HTTP or HTTPS")
    parser.add_argument("--timeout", type=float, default=10.0, help="Request timeout in seconds (default: 10)")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    try:
        tables = fetch_tables(args.url, timeout=args.timeout)
    except (ValueError, RuntimeError) as error:
        LOGGER.error("%s", error)
        return 2
    print(json.dumps(tables, indent=2, ensure_ascii=False))
    LOGGER.info("Extracted %d table(s).", len(tables))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
