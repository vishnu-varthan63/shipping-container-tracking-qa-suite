# Shipping & Container Tracking Exploratory QA Suite

[![QA CI Pipeline](https://github.com/vishnu-varthan63/shipping-container-tracking-qa-suite/actions/workflows/qa_ci.yml/badge.svg)](https://github.com/vishnu-varthan63/shipping-container-tracking-qa-suite/actions/workflows/qa_ci.yml)

**Role:** Application Test Engineer (QA) | **Domain:** Maritime Shipping & Logistics | **Stack:** Exploratory Testing, Boundary Value Analysis, Python `pytest`, GitHub Actions CI

![Shipping QA Coverage and Exploratory Bugs](./charts/shipping_qa_coverage.png)

## Highlights
- **Exploratory Testing Charter & Bug Hunt:** Identified **8 high-signal maritime domain bugs** (`2 P1 Blockers`, `4 P2 Majors`, `2 P3 Minors`) covering out-of-order EDI container webhooks, duplicate event IDs, UTC timezone ETA drift, and demurrage free-time boundaries (`5.0` vs `5.01` days).
- **Automated Pytest Suite:** Validates ISO 6346 container IDs, Bill of Lading (`B/L`) sanitization, monotonic milestone state machines, UTC transit calculations, and demurrage SLA boundaries on every push via **GitHub Actions CI**.

## Artifacts
| Artifact | Description | Link |
| :--- | :--- | :--- |
| **Exploratory Test Charter** | Session-based heuristics across 5 shipping risk areas | [01_Exploratory_Test_Charter.md](./docs/01_Exploratory_Test_Charter.md) |
| **Exploratory Bug Reports** | 8 logged defects with root causes and fixes | [02_Exploratory_Bug_Reports.md](./docs/02_Exploratory_Bug_Reports.md) |
| **Test Case CSV** | Structured shipping & boundary value test cases | [cargo_tracking_test_cases.csv](./docs/cargo_tracking_test_cases.csv) |
| **Tracker & Pytest Suite** | Container engine + automated test suite | [container_tracker.py](./src/container_tracker.py) & [test_container_tracking.py](./tests/test_container_tracking.py) |
| **GitHub Actions CI** | Automated CI workflow running `pytest -v` on every push | [qa_ci.yml](./.github/workflows/qa_ci.yml) |

## Run Locally
```bash
pip install -r requirements.txt
pytest -v
```
