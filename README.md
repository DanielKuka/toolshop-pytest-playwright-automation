# Toolshop QA Automation - Python · pytest · Playwright · requests

UI + API test automation framework against the public demo shop
[Practice Software Testing](https://practicesoftwaretesting.com) (API: `api.practicesoftwaretesting.com`).

## Stack
| Area | Tool |
|---|---|
| Test runner | **pytest** (markers, fixtures, parametrization) |
| UI | **Playwright for Python** (`pytest-playwright`), Page Object Model |
| API | **requests** + **pydantic** response contracts |
| Parallel / stability | `pytest-xdist`, `pytest-rerunfailures` |
| Reporting | **Allure** (`allure-pytest`), Playwright traces + screenshots on failure |
| CI | Docker image + `Jenkinsfile` |

## Project layout
```
api_client/   ApiClient (requests wrapper) + pydantic models (contracts)
pages/        Page Objects (BasePage, Home, Product, Cart, Login, Register, Account)
utils/        data builders (unique users via Faker, fluent UserBuilder)
config/       settings from env (.env supported)
tests/api/    products, auth, cart
tests/ui/     login, registration, catalog, cart, checkout e2e
conftest.py   fixtures: api, user, token, auth_page (UI logged in without UI login)
```

## Key ideas
- **API as test-data layer for UI.** Users are created through the API (`user` fixture) and the browser is
  authenticated by injecting the token (`auth_page`) - UI tests don't waste time on login/registration.
- **Isolation.** Every test creates its own unique user; no shared state, safe to run with `-n`.
- **Contracts.** Responses are validated with pydantic models, so schema drift fails the test.
- **Stable locators.** `get_by_test_id` mapped to the app's `data-test` attribute; web-first assertions, no sleeps.
- **Markers:** `smoke`, `regression`, `api`, `ui`, `e2e`.

## Quick start (new machine)
Requirements: **Python 3.10+** and git. Nothing else - the target site is public.

```bash
git clone https://github.com/DanielKuka/toolshop-pytest-playwright-automation.git
cd toolshop-pytest-playwright-automation

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

pytest -n 4                        # full suite, ~20 s
```
Always run `pytest` from the activated `.venv` (a global pytest will not have the dependencies).

**Optional - test-data cleanup.** Tests create users on the shared demo site. To have them deleted
automatically at the end of the run, copy the env template (it contains the demo site's public admin login):
```bash
cp .env.example .env
```
Without `.env` the tests still pass; the users are just left behind (a warning is logged).

**Known limitation.** The demo site sits behind Cloudflare, which can show a bot check to traffic from
data-center IPs (e.g. CI runners). UI tests may fail there while API tests pass; from a normal
home/office connection everything runs fine.

## Run
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium

pytest                      # everything
pytest -n 4                 # in parallel
pytest -m smoke             # quick sanity
pytest -m api               # backend only
pytest -m "ui and not e2e"
pytest --headed --slowmo 300 tests/ui/test_cart_ui.py
pytest --browser firefox --browser webkit     # cross-browser (playwright install firefox webkit)
```

### Reports
```bash
brew install allure        # once
allure serve allure-results
```
Failed UI tests keep a Playwright trace + screenshot in `test-results/`
(`playwright show-trace test-results/<test>/trace.zip`).

### Docker
```bash
docker build -t toolshop-qa .
docker run --rm toolshop-qa -m smoke
```

## Notes
- The target is a shared public demo: tests only create new users and read the catalog, never modify existing data.
- Sorting in the UI queries the catalog with the HTTP method `QUERY` (body, not URL) - see `HomePage.sort_by`.
