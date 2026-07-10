# JioHome Automation - Test Execution Commands
python run_suite.py regression          # enterprise suite execution
python run_suite.py smoke
python run_suite.py nightly --skip-preflight
python run_suite.py --list-suites
python run_suite.py tests/login -v        # legacy pytest forwarding










## Suite Execution

### Run Login Suite

```bash
python run_tests.py --suite login
```

### Run Control Suite

```bash
python run_tests.py --suite control
```

### Run Network Suite

```bash
python run_tests.py --suite network
```

### Run More Suite

```bash
python run_tests.py --suite more
```

### Run Smoke Suite

```bash
python run_tests.py --suite smoke
```

### Run Regression Suite

```bash
python run_tests.py --suite regression
```

### Run Complete Automation Suite

```bash
python run_tests.py --suite all
```

---

# Parental Control Tests

## Create Member

```bash
pytest tests/parental_control/test_create_member.py -v
```

## Member Management

```bash
pytest tests/parental_control/test_member_management.py -v
```

## Profile Settings

```bash
pytest tests/parental_control/test_profile_settings.py -v
```

## Pause Internet

```bash
pytest tests/parental_control/test_pause_internet.py -v
```

## Block Internet

```bash
pytest tests/parental_control/test_block_internet.py -v
```

## Block Content

```bash
pytest tests/parental_control/test_block_content.py -v
```

---

# Execute Individual Test Functions

## Create Single Member

```bash
pytest tests/parental_control/test_create_member.py::TestCreateMember::test_create_single_member -v
```

## Pause Internet

```bash
pytest tests/parental_control/test_pause_internet.py::TestPauseInternet::test_pause_internet -v
```

## Resume Internet

```bash
pytest tests/parental_control/test_pause_internet.py::TestPauseInternet::test_resume_internet -v
```

## Block Apps & Websites

```bash
pytest tests/parental_control/test_block_content.py::TestBlockContent::test_block_apps_and_websites -v
```

---

# Folder Execution

## Execute All Parental Control Tests

```bash
pytest tests/parental_control -v
```

## Execute All Login Tests

```bash
pytest tests/login -v
```

## Execute All Network Tests

```bash
pytest tests/network -v
```

## Execute All More Tests

```bash
pytest tests/more -v
```

## Execute Complete Tests Folder

```bash
pytest tests -v
```

---

# Debug Commands

## Show Detailed Logs

```bash
pytest -v -s
```

## Stop On First Failure

```bash
pytest -x
```

## Re-run Last Failed Tests

```bash
pytest --lf
```

## Show All Collected Tests

```bash
pytest --collect-only
```

## Show Available Fixtures

```bash
pytest --fixtures
```

---

# Reporting

## Generate Allure Report

```bash
allure generate allure-results -o allure-report --clean
```

## Open Allure Report

```bash
allure serve allure-results
```

---

# Recommended Commands

## Daily Development

```bash
pytest tests/parental_control/test_create_member.py -v -s
```

## Before Commit

```bash
python run_tests.py --suite smoke
```

## Before Release

```bash
python run_tests.py --suite regression
```

## Full Validation

```bash
python run_tests.py --suite all
```
