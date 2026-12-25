# BeautifulSoup Web Sourcing

A small, reusable table scraper for public web pages. It fetches HTTP(S) pages, parses every HTML table with BeautifulSoup, and prints structured JSON.

## Requirements

- Python 3.10 or newer
- pip

## Set up

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, create the environment with `py -m venv .venv` and activate it with `.venv\Scripts\Activate.ps1`.

## Run

```sh
python table_scraper.py https://example.com
```

Replace the example URL with a public page that contains tables. The command prints each table's headers and rows as JSON. Use `--timeout 20` to change the request timeout. Non-HTTP(S) URLs, empty input, network errors, and responses larger than 5 MB produce clear errors.

## Test

```sh
python -m unittest discover -v
```

Tests use local HTML fixtures, so they do not depend on a third-party portal being online.

## Design notes

The parser keeps table structure and normalizes whitespace without assuming a fixed column count. Python's standard-library `urllib` handles retrieval to keep dependencies small; BeautifulSoup handles HTML structure. Network timeouts and a response-size limit avoid unbounded waits and downloads. Sites that render tables only in JavaScript need a browser-based source and are outside this project's scope.
