# 🧪 Bharat Climate Twin AI — Test Suite

The `tests/` directory houses unit, integration, and performance tests for the entire Bharat Climate Twin stack. Testing is automated using **PyTest** and integrated into standard CI/CD lint checking.

---

## 📂 Test Layout

The test subdirectories mirrors the project modules:

```
tests/
├── conftest.py            # Global PyTest fixtures (mock databases, JWT auth tokens, IMD grids)
├── backend/               # FastAPI route and dependency injection tests
├── ai/                    # AI Engine input arrays shapes and model prediction verification
└── core/                  # Simulation numerical solver equations and risk index threshold verification
```

---

## ⚡ Running Tests

### 1. Install test dependencies
Ensure test dependencies are installed in your environment:
```bash
pip install pytest pytest-cov pytest-asyncio httpx
```

### 2. Run the test suite
Execute the full test suite from the project root:
```bash
pytest tests/
```

### 3. Generate coverage reports
Check code coverage percentages across all services:
```bash
pytest --cov=backend --cov=ai-engine --cov=climate-twin-core tests/ --cov-report=html
```
This writes a visual report to `htmlcov/index.html`.
