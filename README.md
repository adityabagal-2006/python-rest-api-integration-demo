# Python REST API Integration Demo

A small portfolio project demonstrating a read-only integration with the public [DummyJSON products API](https://dummyjson.com/docs/products).

## What it demonstrates

- Making HTTP GET requests with a timeout.
- Paginating through records using `limit` and `skip`.
- Retrying transient HTTP failures (including 429 and common 5xx responses) with exponential backoff and `Retry-After` support.
- Validating the API response before using it.
- Writing structured application logs.
- Saving a JSON snapshot safely using a temporary file and atomic replacement.
- Unit testing pagination and file output without making network requests.

## Requirements

- Python 3.10 or newer
- Internet access to call the public demo API

## Run on Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m integration_demo --page-size 30 --output data/products.json
```

The script logs progress in the terminal and writes the downloaded records to `data/products.json`.

## Run the tests

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

## Project structure

```text
src/integration_demo/
  client.py       HTTP client, timeout, retry policy, response validation
  sync.py         Pagination and safe JSON export
  __main__.py     Command-line interface and logging setup
tests/
  test_sync.py    Offline unit tests
```

## Scope and limitations

This is an educational demonstration, not a production deployment. It uses a public read-only API, so it does not demonstrate authentication, webhooks, MySQL, scheduled jobs, or synchronization with a private ERP/POS system. Those features would need to be implemented and tested against the relevant system before claiming that experience.

The retry policy is configured for GET requests only. Do not automatically retry non-idempotent write operations unless the API and your implementation support idempotency.

## Suggested next improvements

1. Add a MySQL staging table and safe upsert logic.
2. Add an authenticated API integration using a sandbox account and environment variables for credentials.
3. Add a webhook endpoint with signature verification and duplicate-event protection.
4. Add monitoring/alerts and a scheduled run.

## How to present this project

Describe it accurately as a self-built portfolio demonstration. Be ready to explain the request flow, pagination, retry handling, response validation, atomic file writing, tests, and current limitations. Do not describe it as a production integration or claim that it has been deployed for a client.
