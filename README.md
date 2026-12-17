# Toolshop QA Automation - Python · pytest · Playwright · requests

[![tests](https://github.com/DanielKuka/toolshop-pytest-playwright-automation/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/DanielKuka/toolshop-pytest-playwright-automation/actions/workflows/tests.yml)

**[Live Allure report](https://danielkuka.github.io/toolshop-pytest-playwright-automation/)** (updated on every push to `main`)

UI + API test automation framework for the demo shop
[Practice Software Testing](https://practicesoftwaretesting.com) (open-source Angular + Laravel app).
Locally the tests run against the public demo site; in CI they run against a copy of the app started in Docker.

## Stack
| Area | Tool |
|---|---|
| Test runner | **pytest** (markers, fixtures, parametrization) |
| UI | **Playwright for Python** (`pytest-playwright`), Page Object Model |
| API | **requests** + **pydantic** response contracts |
| Parallel / stability | `pytest-xdist`, `pytest-rerunfailures` |
| Reporting | **Allure** (`allure-pytest`), Playwright traces + screenshots on failure |
| CI | **GitHub Actions** (app under test started in Docker inside the job), `Jenkinsfile`, test-runner `Dockerfile` |

## Project layout
```
api_client/   ApiClient (requests wrapper) + pydantic models (contracts)
pages/        Page Objects (BasePage, Home, Product, Cart, Login, Register, Account)
utils/        data builders (unique users via Faker, fluent UserBuilder)
config/       settings from env (.env supported)
ci/           compose override used by CI to start the app under test
.github/      GitHub Actions workflow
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

By default the tests hit the public demo site, which sits behind Cloudflare. From a normal home/office
connection this works; from data-center IPs (e.g. cloud CI) Cloudflare may show a bot check and UI tests fail.
That is why CI runs against a local copy of the app - see [CI](#ci-github-actions) below.

## CI (GitHub Actions)
Workflow: [`.github/workflows/tests.yml`](.github/workflows/tests.yml). It runs on every push to `main`, on pull
requests and on demand.

What a run does:
1. Checks out this repo and the open-source app under test (pinned to a commit, used only to run it, not copied here).
2. Starts the app with Docker Compose (API, UI, DB), migrates and seeds the database, waits until it is healthy.
3. Runs the whole suite with `pytest -n 4 --reruns 1` against `localhost` - no shared site, no Cloudflare, no secrets.
4. Uploads artifacts: Allure results always, Playwright traces + screenshots when something fails.
5. On `main`, a second job builds the Allure report and publishes it to GitHub Pages (link at the top of this README).

**Run it without cloning anything:** GitHub -> *Actions* -> *tests* -> *Run workflow*; optionally enter a marker
(`smoke`, `api`, `ui`, `e2e`) to run a subset. Triggering a run needs write access to the repository; anyone can
fork it and run the same workflow in their fork, and view the results of existing runs.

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
- Locally the target is a shared public demo: tests only create new users (deleted afterwards via the admin API when
  `ADMIN_EMAIL`/`ADMIN_PASSWORD` are set) and read the catalog, never touching existing data.
- Sorting in the UI queries the catalog with the HTTP method `QUERY` (body, not URL) - see `HomePage.sort_by`.
