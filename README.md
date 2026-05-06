# PickPro 2.0 API Automation Framework

API automation framework for PickPro 2.0 services using Python, Pytest, Requests, and Allure Reporting.

---

# Tech Stack

- Python 3.11
- Pytest
- Requests
- Allure Reporting
- python-dotenv
- VS Code

---

# Features

- Service-based API automation framework
- Environment-based configuration
- Reusable API client
- Dynamic test data generation
- Response validation utilities
- Logging support
- Pytest markers for categorization
- HTML and Allure reporting
- Positive and negative API validation support

---

# Project Structure

```text
PICKPRO-2.0-API-AUTOMATION-FRAMEWORK/
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── docs/
│   └── code_review.md
│
├── scripts/
│   └── setup_check.py
│
├── services/
│   ├── __init__.py
│   └── api_client.py
│
├── test_data/
│   ├── fixture_data.py
│   │
│   ├── order_service/
│   │   ├── __init__.py
│   │   └── create_order_test_data.py
│   │
│   └── settings_service/
│       ├── __init__.py
│       └── order_manager_settings_test_data.py
│
├── tests/
│   ├── unit/
│   │
│   ├── order_service/
│   │   ├── test_create_order_api.py
│   │   └── test_get_order_by_id_api.py
│   │
│   └── settings_service/
│       └── test_get_order_manager_settings_api.py
│
├── utils/
│   ├── __init__.py
│   ├── logger.py
│   └── validators.py
│
├── .env.example
├── .gitignore
├── conftest.py
├── pytest.ini
├── README.md
├── requirements.txt
└── requirements-dev.txt
```

---

# Setup Instructions

## Prerequisites

- Python 3.11+
- pip
- Git
- Visual Studio Code

---

# Clone Repository

```bash
git clone <repository-url>
cd pickpro-2.0-api-automation-framework
```

---

# Create Virtual Environment

## Windows

```bash
python -m venv venv
venv\Scripts\activate
```

## macOS/Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

---

# Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Install Dev Dependencies

```bash
pip install -r requirements-dev.txt
```

---

# Configure Environment

Copy `.env.example` to `.env`

## Windows

```bash
copy .env.example .env
```

## macOS/Linux

```bash
cp .env.example .env
```

Update `.env` with environment-specific values.

---

# Running Tests

## Run all tests

```bash
pytest
```

## Run Create Order API tests

```bash
pytest tests/order_service/test_create_order_api.py -v
```

## Run Get Order By ID API tests

```bash
pytest tests/order_service/test_get_order_by_id_api.py -v
```

## Run Settings Service API tests

```bash
pytest tests/settings_service/test_get_order_manager_settings_api.py -v
```

## Run single test case

```bash
pytest tests/order_service/test_create_order_api.py -v -k "test_create_order_returns_success"
```

---

# Run Tests by Marker

```bash
pytest -m smoke
pytest -m regression
pytest -m get
pytest -m post
pytest -m put
pytest -m delete
```

---

# Reporting

## Generate HTML Report

```bash
pytest --html=reports/report.html --self-contained-html
```

## Generate Allure Results

```bash
pytest --alluredir=allure-results
```

## Open Allure Report

```bash
allure serve allure-results
```

---

# Pytest Markers

| Marker | Description |
|---|---|
| smoke | Smoke scenarios |
| regression | Regression scenarios |
| get | GET API scenarios |
| post | POST API scenarios |
| put | PUT API scenarios |
| delete | DELETE API scenarios |
| performance | Response time validations |
| security | Authentication and authorization validations |

---

# Reports and Logs

- HTML reports → `reports/`
- Allure results → `allure-results/`
- Logs → `logs/`

These folders are ignored from Git commits.

---

# Contribution Guidelines

- Follow existing folder structure
- Add reusable logic in `services/` and `utils/`
- Keep test data in `test_data/`
- Keep environment-specific values in `.env`
- Never commit `.env`, reports, logs, cache files, or secrets
- Run tests locally before creating PR

---

# Notes

This framework is designed for PickPro 2.0 API automation and can be extended for additional services, modules, and endpoints.