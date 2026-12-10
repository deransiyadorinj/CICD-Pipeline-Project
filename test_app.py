"""Comprehensive automated test suite for the Employee Management application.

Covers positive, negative, boundary, type-safety, and exception-handling cases.
All tests in this normal suite are designed to pass when the codebase is healthy.
"""

from __future__ import annotations

import math

import pytest

from app import (
    MAX_BASE_SALARY,
    MAX_EXPERIENCE_YEARS,
    MAX_PERFORMANCE_RATING,
    MIN_BASE_SALARY,
    MIN_EXPERIENCE_YEARS,
    MIN_PERFORMANCE_RATING,
    DuplicateEmployeeError,
    Employee,
    EmployeeManagementError,
    EmployeeManager,
    EmployeeNotFoundError,
    InvalidEmployeeError,
    calculate_bonus,
    calculate_salary_breakdown,
    run_demo,
    validate_base_salary,
    validate_department,
    validate_email,
    validate_employee_data,
    validate_employee_id,
    validate_name,
    validate_performance_rating,
    validate_years_of_experience,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def manager() -> EmployeeManager:
    """Provide a fresh EmployeeManager instance for each test."""
    return EmployeeManager()


@pytest.fixture
def sample_manager(manager: EmployeeManager) -> EmployeeManager:
    """Provide an EmployeeManager pre-populated with two valid employees."""
    manager.add_employee(
        employee_id="EMP-101",
        name="Alice Johnson",
        email="alice@company.com",
        department="Engineering",
        base_salary=80_000,
        performance_rating=5,
        years_of_experience=4,
    )
    manager.add_employee(
        employee_id="EMP-102",
        name="Bob Smith",
        email="bob@company.com",
        department="Finance",
        base_salary=60_000,
        performance_rating=3,
        years_of_experience=2,
    )
    return manager


# ---------------------------------------------------------------------------
# Positive Validation Tests
# ---------------------------------------------------------------------------


def test_validate_employee_data_normalizes_valid_inputs() -> None:
    """Valid inputs should be normalized (ID uppercased, email lowercased, etc.)."""
    employee = validate_employee_data(
        employee_id="  emp-01 ",
        name="  Jane   Doe-Smith ",
        email="  JANE.DOE@Company.COM ",
        department="  engineering ",
        base_salary=75_000.126,
        performance_rating=4,
        years_of_experience=6,
    )
    assert isinstance(employee, Employee)
    assert employee.employee_id == "EMP-01"
    assert employee.name == "Jane Doe-Smith"
    assert employee.email == "jane.doe@company.com"
    assert employee.department == "Engineering"
    assert employee.base_salary == 75_000.13
    assert employee.performance_rating == 4
    assert employee.years_of_experience == 6


@pytest.mark.parametrize(
    ("raw_dept", "expected"),
    [
        ("engineering", "Engineering"),
        ("HR", "HR"),
        ("finance", "Finance"),
        ("SALES", "Sales"),
        ("Operations", "Operations"),
        ("marketing", "Marketing"),
    ],
)
def test_validate_department_canonical_names(raw_dept: str, expected: str) -> None:
    """All supported departments should normalize regardless of case."""
    assert validate_department(raw_dept) == expected


# ---------------------------------------------------------------------------
# Negative Validation, Missing Values & Incorrect Type Tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "bad_id", ["", "   ", None, 123, "A", "A" * 21, "EMP 101", "EMP@1"]
)
def test_validate_employee_id_rejects_invalid_values(bad_id: object) -> None:
    """Missing, wrong-type, too-short/long, or special-char IDs must fail."""
    with pytest.raises(InvalidEmployeeError):
        validate_employee_id(bad_id)


@pytest.mark.parametrize("bad_name", ["", "   ", None, 42, "A", "123Bob", "Alice@Work"])
def test_validate_name_rejects_invalid_values(bad_name: object) -> None:
    """Invalid or non-string names must raise InvalidEmployeeError."""
    with pytest.raises(InvalidEmployeeError):
        validate_name(bad_name)


@pytest.mark.parametrize(
    "bad_email",
    ["", "   ", None, 99, "not-an-email", "user@", "@domain.com", "user@domain"],
)
def test_validate_email_rejects_invalid_values(bad_email: object) -> None:
    """Malformed, missing, or non-string emails must raise InvalidEmployeeError."""
    with pytest.raises(InvalidEmployeeError):
        validate_email(bad_email)


@pytest.mark.parametrize("bad_dept", ["", "   ", None, 10, "Legal", "Support"])
def test_validate_department_rejects_invalid_values(bad_dept: object) -> None:
    """Unknown or non-string departments must raise InvalidEmployeeError."""
    with pytest.raises(InvalidEmployeeError):
        validate_department(bad_dept)


@pytest.mark.parametrize(
    "bad_salary",
    [
        None,
        "50000",
        True,
        False,
        -100,
        0,
        MIN_BASE_SALARY - 0.01,
        MAX_BASE_SALARY + 0.01,
        math.nan,
        math.inf,
        -math.inf,
    ],
)
def test_validate_base_salary_rejects_invalid_types_and_bounds(
    bad_salary: object,
) -> None:
    """Non-numeric, boolean, non-finite, or out-of-range salaries must fail."""
    with pytest.raises(InvalidEmployeeError):
        validate_base_salary(bad_salary)


@pytest.mark.parametrize(
    "bad_rating",
    [
        None,
        "5",
        3.5,
        True,
        False,
        MIN_PERFORMANCE_RATING - 1,
        MAX_PERFORMANCE_RATING + 1,
    ],
)
def test_validate_performance_rating_rejects_invalid_inputs(bad_rating: object) -> None:
    """Non-integer, boolean, or out-of-range performance ratings must fail."""
    with pytest.raises(InvalidEmployeeError):
        validate_performance_rating(bad_rating)


@pytest.mark.parametrize(
    "bad_years",
    [
        None,
        "3",
        2.5,
        True,
        False,
        MIN_EXPERIENCE_YEARS - 1,
        MAX_EXPERIENCE_YEARS + 1,
    ],
)
def test_validate_years_of_experience_rejects_invalid_inputs(bad_years: object) -> None:
    """Non-integer, boolean, or out-of-range experience years must fail."""
    with pytest.raises(InvalidEmployeeError):
        validate_years_of_experience(bad_years)


# ---------------------------------------------------------------------------
# Boundary Condition Tests
# ---------------------------------------------------------------------------


def test_boundary_values_for_salary_rating_experience_and_id() -> None:
    """Exact minimum and maximum allowed values must succeed."""
    min_emp = validate_employee_data(
        employee_id="E1",  # length 2 (min)
        name="Al",  # length 2 (min)
        email="a@b.co",
        department="HR",
        base_salary=MIN_BASE_SALARY,
        performance_rating=MIN_PERFORMANCE_RATING,
        years_of_experience=MIN_EXPERIENCE_YEARS,
    )
    max_emp = validate_employee_data(
        employee_id="E" * 20,  # length 20 (max)
        name="Maximus Aurelius",
        email="max@company.org",
        department="Marketing",
        base_salary=MAX_BASE_SALARY,
        performance_rating=MAX_PERFORMANCE_RATING,
        years_of_experience=MAX_EXPERIENCE_YEARS,
    )
    assert min_emp.base_salary == MIN_BASE_SALARY
    assert min_emp.performance_rating == MIN_PERFORMANCE_RATING
    assert min_emp.years_of_experience == MIN_EXPERIENCE_YEARS
    assert max_emp.base_salary == MAX_BASE_SALARY
    assert max_emp.performance_rating == MAX_PERFORMANCE_RATING
    assert max_emp.years_of_experience == MAX_EXPERIENCE_YEARS


# ---------------------------------------------------------------------------
# Bonus & Salary Calculation Tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("rating", "years", "expected_bonus"),
    [
        (1, 0, 0.0),  # 0% + 0% = 0%
        (2, 0, 5_000.0),  # 5% + 0% = 5%
        (3, 5, 15_000.0),  # 10% + 5% = 15%
        (4, 10, 25_000.0),  # 15% + 10% = 25%
        (5, 25, 35_000.0),  # 25% + capped 10% = 35%
    ],
)
def test_calculate_bonus_rates_and_experience_cap(
    rating: int, years: int, expected_bonus: float
) -> None:
    """Bonus calculation should combine rating tier and capped experience bonus."""
    assert calculate_bonus(100_000, rating, years) == expected_bonus


def test_calculate_salary_breakdown_with_allowances_and_deductions() -> None:
    """Gross and net salary should reflect base + bonus + allowances - deductions."""
    result = calculate_salary_breakdown(
        base_salary=50_000,
        performance_rating=4,  # 15%
        years_of_experience=5,  # 5% -> total 20% = 10,000
        allowances=2_500,
        deductions=7_500,
    )
    assert result == {
        "base_salary": 50_000.0,
        "bonus": 10_000.0,
        "allowances": 2_500.0,
        "deductions": 7_500.0,
        "gross_salary": 62_500.0,
        "net_salary": 55_000.0,
    }


def test_calculate_salary_breakdown_deductions_equal_gross_boundary() -> None:
    """Deductions equal to gross salary should yield net_salary of 0.0."""
    result = calculate_salary_breakdown(
        base_salary=10_000,
        performance_rating=1,  # 0 bonus
        years_of_experience=0,
        allowances=0,
        deductions=10_000,
    )
    assert result["net_salary"] == 0.0


def test_calculate_salary_breakdown_rejects_negative_or_excessive_values() -> None:
    """Negative allowances/deductions or deductions > gross must raise errors."""
    with pytest.raises(InvalidEmployeeError, match="Allowances cannot be negative"):
        calculate_salary_breakdown(50_000, 3, allowances=-1)

    with pytest.raises(InvalidEmployeeError, match="Deductions cannot be negative"):
        calculate_salary_breakdown(50_000, 3, deductions=-1)

    with pytest.raises(InvalidEmployeeError, match="cannot exceed gross salary"):
        calculate_salary_breakdown(10_000, 1, deductions=10_001)


# ---------------------------------------------------------------------------
# EmployeeManager CRUD & Exception Handling Tests
# ---------------------------------------------------------------------------


def test_add_and_retrieve_employee(manager: EmployeeManager) -> None:
    """Adding an employee allows retrieving their normalized record."""
    created = manager.add_employee(
        employee_id="emp-500",
        name="Clara Oswald",
        email="clara@company.com",
        department="operations",
        base_salary=70_000,
        performance_rating=4,
        years_of_experience=3,
    )
    fetched = manager.get_employee("EMP-500")
    assert fetched == created
    assert fetched.department == "Operations"


def test_add_duplicate_employee_raises_error(sample_manager: EmployeeManager) -> None:
    """Adding an employee with an existing ID (case-insensitive) must fail."""
    with pytest.raises(DuplicateEmployeeError, match="already exists"):
        sample_manager.add_employee(
            employee_id="emp-101",
            name="Another Person",
            email="other@company.com",
            department="HR",
            base_salary=50_000,
            performance_rating=3,
        )


def test_get_missing_employee_raises_not_found(manager: EmployeeManager) -> None:
    """Retrieving a non-existent employee must raise EmployeeNotFoundError."""
    with pytest.raises(EmployeeNotFoundError, match="was not found"):
        manager.get_employee("EMP-999")


def test_list_employees_all_and_filtered(sample_manager: EmployeeManager) -> None:
    """Listing supports returning all employees or filtering by department."""
    assert len(sample_manager.list_employees()) == 2
    eng_only = sample_manager.list_employees(department="engineering")
    assert len(eng_only) == 1
    assert eng_only[0].employee_id == "EMP-101"


def test_update_performance_rating_and_payroll(
    sample_manager: EmployeeManager,
) -> None:
    """Updating rating recalculates payroll accurately."""
    updated = sample_manager.update_performance_rating("EMP-102", 5)
    assert updated.performance_rating == 5

    payroll = sample_manager.get_employee_payroll(
        "EMP-102", allowances=1_000, deductions=4_000
    )
    # 60,000 * (0.25 + 0.02) = 16,200 bonus; gross = 77,200; net = 73,200
    assert payroll["bonus"] == 16_200.0
    assert payroll["gross_salary"] == 77_200.0
    assert payroll["net_salary"] == 73_200.0


def test_remove_employee_and_missing_remove(sample_manager: EmployeeManager) -> None:
    """Removing an employee deletes it; removing again raises EmployeeNotFoundError."""
    removed = sample_manager.remove_employee("EMP-101")
    assert removed.employee_id == "EMP-101"
    with pytest.raises(EmployeeNotFoundError):
        sample_manager.remove_employee("EMP-101")


def test_custom_exception_hierarchy() -> None:
    """All domain exceptions inherit from EmployeeManagementError."""
    assert issubclass(InvalidEmployeeError, EmployeeManagementError)
    assert issubclass(DuplicateEmployeeError, EmployeeManagementError)
    assert issubclass(EmployeeNotFoundError, EmployeeManagementError)


def test_run_demo_executes_without_error(capsys: pytest.CaptureFixture[str]) -> None:
    """CLI demo function should print summary output and handle demo error cleanly."""
    run_demo()
    captured = capsys.readouterr()
    assert "Employee Management System" in captured.out
    assert "Handled invalid input cleanly" in captured.out
