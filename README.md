# CI/CD Pipeline That Blocks Bad Merges

![CI Pipeline Status](https://github.com/<GITHUB_USERNAME>/<REPO_NAME>/actions/workflows/ci.yml/badge.svg)

> **Note:** Replace `<GITHUB_USERNAME>/<REPO_NAME>` in the badge URL above with your GitHub username and repository name after pushing this project to GitHub.

---

## 1. Project Introduction

This project demonstrates a real-world **Continuous Integration and Continuous Delivery (CI/CD)** workflow used by software engineering teams to protect production branches from bugs, style violations, and broken business logic.

It pairs a modular **Python Employee Management backend** (`app.py`) with an automated **pytest** suite (`test_app.py`), **Ruff** linting and formatting checks, a **GitHub Actions** pipeline (`.github/workflows/ci.yml`), and **GitHub Branch Protection / Repository Rulesets** so that faulty code cannot be merged into `main`.

---

## 2. Problem Statement

When developers push directly to `main` or merge Pull Requests without automated checks:
- Broken logic (such as wrong salary or bonus formulas) reaches the main branch.
- Unhandled invalid inputs cause runtime crashes in production.
- Inconsistent formatting and lint issues degrade maintainability.
- Code reviews waste human time catching issues a machine can catch in seconds.

**Solution:** Enforce an automated quality gate where every push and Pull Request runs **Ruff** and **pytest** on GitHub-hosted runners, and configure **GitHub Branch Protection / Rulesets** so merging into `main` is **technically blocked** unless all required checks pass.

---

## 3. Project Objectives

- Automatically trigger checks whenever code is pushed or a Pull Request is opened/updated.
- Run automated unit, validation, boundary, and exception tests with `pytest`.
- Enforce code quality, bug-risk rules, and formatting standards with `Ruff`.
- Validate Pull Requests before human review or merge.
- Block merges to `main` whenever required CI status checks fail.
- Allow merging only when all mandatory checks pass.
- Demonstrate **Continuous Integration** (automated build/lint/test on every change) and **Continuous Delivery readiness** (keeping `main` always clean, verified, and deployable).

---

## 4. Technologies Used

| Technology | Purpose |
| :--- | :--- |
| **Python (3.10+ / 3.12 on CI)** | Backend Employee Management application using pure standard library |
| **pytest** | Automated unit, boundary, negative, and exception testing |
| **Ruff** | High-speed Python linting (`ruff check`) and formatting (`ruff format`) |
| **Git** | Local version control and feature-branch workflow |
| **GitHub** | Remote repository hosting, Pull Requests, and Branch Protection Rules |
| **GitHub Actions** | Cloud-hosted CI/CD automation runners (`ubuntu-latest`) |
| **YAML** | Declarative CI pipeline definition |

Lightweight by design: zero heavy frameworks, databases, or containers — runs smoothly on a Ryzen 3 / 8 GB RAM laptop.

---

## 5. Architecture & CI/CD Workflow Explanation

```text
Developer Feature Branch (e.g., feature/salary-update)
        │
        ▼  git push + Open Pull Request -> main
┌───────────────────────────────────────────────────────────┐
│              GitHub Actions (.github/workflows/ci.yml)    │
│                                                           │
│   ┌─────────────────────────┐  ┌───────────────────────┐  │
│   │ Job 1: ruff-lint        │  │ Job 2: pytest-tests   │  │
│   │ - Checkout repo         │  │ - Checkout repo       │  │
│   │ - Setup Python 3.12     │  │ - Setup Python 3.12   │  │
│   │ - pip install deps      │  │ - pip install deps    │  │
│   │ - ruff check .          │  │ - pytest              │  │
│   │ - ruff format --check . │  │                       │  │
│   └────────────┬────────────┘  └───────────┬───────────┘  │
└────────────────┼───────────────────────────┼──────────────┘
                 │                           │
                 └─────────────┬─────────────┘
                               ▼
            GitHub Branch Protection / Ruleset Gate
              ├── Any Check FAILS ──► Merge BLOCKED ❌
              └── All Checks PASS ──► Merge ALLOWED ✅ ──► main (Deployable)
```

### How CI and CD Concepts Apply Here
- **Continuous Integration (CI):** Every developer change is automatically integrated, linted, and tested in a clean environment (`ubuntu-latest`) via GitHub Actions on `push` and `pull_request` events.
- **Continuous Delivery (CD):** Because `main` cannot receive unverified commits (direct pushes blocked, failing PRs blocked), the `main` branch stays in a continuously releasable state at all times.

---

## 6. Project Folder Structure

```text
CICD-Pipeline-Project/
│
├── app.py                  # Employee Management logic, validation, and payroll calculations
├── test_app.py             # Comprehensive pytest suite (positive, negative, boundary tests)
├── requirements.txt        # Pinned, reproducible dev/CI dependencies (pytest, ruff)
├── pyproject.toml          # Ruff lint/format rules and pytest configuration
├── README.md               # Complete project documentation and DevOps guide
├── .gitignore              # Ignores venv, caches, and environment files
│
└── .github/
    └── workflows/
        └── ci.yml          # GitHub Actions workflow running Ruff and pytest
```

---

## 7. Installation & Local Setup (Windows PowerShell)

Open **PowerShell** inside the `CICD-Pipeline-Project` folder and run:

```powershell
# 1. Create a virtual environment
python -m venv .venv

# 2. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# 3. Upgrade pip and install pinned dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt
```

> **Tip:** If PowerShell blocks script execution on `Activate.ps1`, run:
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
> Or invoke tools directly via `.\.venv\Scripts\python.exe`, `.\.venv\Scripts\pytest.exe`, and `.\.venv\Scripts\ruff.exe`.

---

## 8. Running the Application, Tests, and Ruff (Windows PowerShell)

### Execute the Application
```powershell
python app.py
```

### Run Automated Tests (`pytest`)
```powershell
pytest
```

### Run Code Quality & Formatting Checks (`Ruff`)
```powershell
# Check for lint issues, unused imports, bug risks, and naming issues
ruff check .

# Check formatting without modifying files
ruff format --check .

# Optional: auto-format files locally before committing
ruff format .
```

---

## 9. GitHub Actions Configuration

The workflow file [ci.yml](.github/workflows/ci.yml) implements secure, maintainable CI practices:

- **Triggers (`on`):**
  - `push` (all branches) — checks code immediately when a developer pushes.
  - `pull_request` (targeting `main`) — runs automatically when a PR is opened or updated with new commits.
  - `workflow_dispatch` — allows manual execution from the GitHub Actions tab.
- **Security (`permissions`):**
  - Uses `permissions: contents: read` (Principle of Least Privilege) so the workflow token cannot modify repository contents or settings.
- **Concurrency:**
  - Automatically cancels outdated runs on the same branch/event when new commits are pushed.
- **Two Parallel Required Jobs:**
  1. `Ruff Lint & Format Check` (`ruff-lint`)
  2. `Automated Tests (pytest)` (`pytest-tests`)
- **Action Pinning & Caching:**
  - Uses current official actions (`actions/checkout@v4`, `actions/setup-python@v5`) and `pip` dependency caching.

---

## 10. Pull Request Workflow & Bad Merge Prevention

> **IMPORTANT:** A GitHub Actions workflow alone **does not** prevent bad merges. It only reports pass/fail status. You **must** enable **Branch Protection Rules** (or **Repository Rulesets**) on GitHub to make those checks mandatory before merging.

### Step A: Upload Project to GitHub (Initial `main` Branch)

```powershell
git init
git branch -M main
git add .
git commit -m "chore: initial Employee Management app, tests, and CI pipeline"
git remote add origin https://github.com/<GITHUB_USERNAME>/<REPO_NAME>.git
git push -u origin main
```

### Step B: Configure Branch Protection on GitHub (Mandatory!)

Do **not** consider merge protection active until you complete these steps on GitHub and test a failing PR:

1. Open your repository on GitHub and go to **Settings** → **Branches** (or **Settings** → **Rules** → **Rulesets**).
2. Click **Add branch protection rule** (or **New branch ruleset** targeting `main`).
3. Set **Branch name pattern** to `main`.
4. Enable these settings:
   - **Require a pull request before merging** (prevents direct pushes to `main` from normal workflow; optionally require 1 approval for team repos).
   - **Require status checks to pass before merging**:
     - Enable **Require branches to be up to date before merging**.
     - Search for and add **both** required status checks (they appear after your first CI run):
       - `Ruff Lint & Format Check`
       - `Automated Tests (pytest)`
   - **Do not allow bypassing the above settings** (applies protection even to repository administrators so direct pushes to `main` are blocked).
   - **Block force pushes** and **Do not allow deletions**.
5. Click **Create** / **Save changes**.

---

## 11. Demonstrating Failed vs. Successful Pipelines

Never leave intentionally failing tests inside `test_app.py` on `main`. Instead, use a **separate feature branch** to prove the CI gate blocks bad merges:

### Method 1: Failed Pipeline Demonstration (Intentionally Failing Test + Lint Error)

1. Create a feature branch:
   ```powershell
   git checkout -b feature/demo-bad-merge
   ```
2. **Option A — Simulate a Logic Bug (Failing `pytest`):**
   Temporarily break `calculate_bonus` in `app.py` (for example, changing `total_bonus = validated_salary * (rating_rate + experience_rate)` to `total_bonus = 0.0`) or run a one-off failing test file outside the main commit, then verify locally:
   ```powershell
   pytest
   ```
   `pytest` fails on bonus and payroll assertions.
3. **Option B — Simulate a Code Quality Error (Failing `Ruff`):**
   Add an unused import such as `import os` at the top of `app.py`, then verify locally:
   ```powershell
   ruff check .
   ```
   `Ruff` fails with `F401: 'os' imported but unused`.
4. Commit and push the broken feature branch, then open a Pull Request targeting `main`:
   ```powershell
   git add app.py
   git commit -m "test: demonstrate CI blocking broken bonus logic"
   git push -u origin feature/demo-bad-merge
   ```
5. **Observe on GitHub Pull Request:**
   - GitHub Actions runs automatically.
   - `Automated Tests (pytest)` (and/or `Ruff Lint & Format Check`) fails with a red **X**.
   - Because Branch Protection requires both checks, the **Merge pull request** button is **blocked**!

### Method 2: Standalone Local Failing-Test Demo (Without Modifying `test_app.py`)

If you want to demonstrate a failing pytest run locally without touching `test_app.py`, run pytest against a temporary one-line command or temporary script in your system temp folder:

```powershell
# Create a temporary failing test in $env:TEMP (outside the repository)
Set-Content -Path "$env:TEMP\demo_fail_check.py" -Value @"
from app import calculate_bonus

def test_intentional_failure_demo():
    # Intentionally wrong expectation to show pytest catching errors
    assert calculate_bonus(100_000, 5, 0) == 100.0
"@
python -m pytest "$env:TEMP\demo_fail_check.py" -c pyproject.toml
Remove-Item "$env:TEMP\demo_fail_check.py"
```

### Method 3: Successful Pipeline Demonstration (Fixing the Branch)

1. Fix the bug / remove the unused import on `feature/demo-bad-merge`.
2. Verify locally before pushing:
   ```powershell
   ruff check .
   ruff format --check .
   pytest
   ```
3. Commit and push the fix to the same feature branch:
   ```powershell
   git add app.py
   git commit -m "fix: restore accurate bonus calculation"
   git push
   ```
4. **Observe on GitHub Pull Request:**
   - GitHub Actions automatically re-runs on the PR update (`synchronize` event).
   - Both `Ruff Lint & Format Check` and `Automated Tests (pytest)` turn **green** ✅.
   - The **Merge pull request** button is now unlocked and safe to merge into `main`.

---

## 12. Screenshots (Portfolio Evidence)

After pushing to GitHub and testing a demo Pull Request, save screenshots in a `docs/screenshots/` folder (or attach them to your portfolio) showing:

1. **Failed Pull Request Check:** GitHub PR showing failing `Automated Tests (pytest)` / `Ruff Lint & Format Check` and the disabled/blocked merge button.
2. **Branch Protection Settings:** GitHub Settings page showing `Require status checks to pass before merging` with both required jobs selected and admin bypass disabled.
3. **Successful Pull Request Check:** GitHub PR after pushing the fix, with green checks and merge enabled.
4. **Local Terminal Output:** PowerShell output showing `ruff check .`, `ruff format --check .`, and `pytest` passing cleanly.

---

## 13. Future Enhancements

- Add **test coverage reporting** with `pytest-cov` and enforce a minimum coverage threshold (e.g., `--cov-fail-under=90`).
- Add a **Python version matrix** (`3.11`, `3.12`, `3.13`) in `ci.yml` for cross-version verification.
- Add **security dependency scanning** (e.g., `pip-audit` or GitHub Dependabot).
- Add **Continuous Deployment (CD)** stage triggered only on `main` (e.g., building a release artifact or deploying to a staging environment after all CI checks pass).
## CI/CD Pipeline Validation

This project uses GitHub Actions to automatically run Ruff code quality checks and Pytest tests before allowing changes to be merged into the main branch.