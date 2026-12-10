"""Employee Management backend module.

Provides modular validation, employee record management, and salary/bonus
calculations with explicit error handling and clear error messages.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Any

# Domain constraints and configuration constants
VALID_DEPARTMENTS: dict[str, str] = {
    "engineering": "Engineering",
    "hr": "HR",
    "finance": "Finance",
    "sales": "Sales",
    "operations": "Operations",
    "marketing": "Marketing",
}

MIN_BASE_SALARY: float = 1_000.0
MAX_BASE_SALARY: float = 1_000_000.0
MIN_PERFORMANCE_RATING: int = 1
MAX_PERFORMANCE_RATING: int = 5
MIN_EXPERIENCE_YEARS: int = 0
MAX_EXPERIENCE_YEARS: int = 50

BONUS_RATES_BY_RATING: dict[int, float] = {
    1: 0.00,  # Needs improvement: 0%
    2: 0.05,  # Developing: 5%
    3: 0.10,  # Meets expectations: 10%
    4: 0.15,  # Exceeds expectations: 15%
    5: 0.25,  # Outstanding: 25%
}

EXPERIENCE_BONUS_RATE_PER_YEAR: float = 0.01  # +1% per year of experience
MAX_EXPERIENCE_BONUS_RATE: float = 0.10  # Capped at +10%

EMPLOYEE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{2,20}$")
NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z\s'-]{1,99}$")
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


class EmployeeManagementError(Exception):
    """Base exception for all Employee Management application errors."""


class InvalidEmployeeError(EmployeeManagementError, ValueError):
    """Raised when employee data or payroll inputs fail validation."""


class DuplicateEmployeeError(EmployeeManagementError, ValueError):
    """Raised when attempting to add an employee with an existing ID."""


class EmployeeNotFoundError(EmployeeManagementError, LookupError):
    """Raised when an employee ID cannot be found in the registry."""


@dataclass
class Employee:
    """Represents a validated employee record."""

    employee_id: str
    name: str
    email: str
    department: str
    base_salary: float
    performance_rating: int
    years_of_experience: int = 0


def _ensure_non_empty_string(value: Any, field_name: str) -> str:
    """Validate that a value is a non-empty string and return it stripped."""
    if not isinstance(value, str):
        raise InvalidEmployeeError(
            f"{field_name} must be a string, got {type(value).__name__}."
        )
    cleaned = value.strip()
    if not cleaned:
        raise InvalidEmployeeError(f"{field_name} cannot be empty or whitespace.")
    return cleaned


def _ensure_strict_int(value: Any, field_name: str) -> int:
    """Validate that a value is an integer (explicitly rejecting booleans)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise InvalidEmployeeError(
            f"{field_name} must be an integer, got {type(value).__name__}."
        )
    return value


def _ensure_finite_number(value: Any, field_name: str) -> float:
    """Validate that a value is a finite int or float (rejecting booleans)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InvalidEmployeeError(
            f"{field_name} must be a number, got {type(value).__name__}."
        )
    numeric_value = float(value)
    if not math.isfinite(numeric_value):
        raise InvalidEmployeeError(f"{field_name} must be a finite number.")
    return numeric_value


def validate_employee_id(employee_id: Any) -> str:
    """Validate and normalize an employee ID (e.g., 'EMP-101')."""
    cleaned = _ensure_non_empty_string(employee_id, "Employee ID")
    if not EMPLOYEE_ID_PATTERN.match(cleaned):
        raise InvalidEmployeeError(
            "Employee ID must be 2-20 characters long and contain only "
            "letters, numbers, hyphens, or underscores."
        )
    return cleaned.upper()


def validate_name(name: Any) -> str:
    """Validate and normalize an employee's full name."""
    cleaned = _ensure_non_empty_string(name, "Employee name")
    normalized = " ".join(cleaned.split())
    if not NAME_PATTERN.match(normalized):
        raise InvalidEmployeeError(
            "Employee name must be 2-100 characters long, start with a letter, "
            "and contain only letters, spaces, hyphens, or apostrophes."
        )
    return normalized


def validate_email(email: Any) -> str:
    """Validate and normalize an employee email address."""
    cleaned = _ensure_non_empty_string(email, "Email").lower()
    if not EMAIL_PATTERN.match(cleaned):
        raise InvalidEmployeeError(
            f"Invalid email format: '{cleaned}'. "
            "Expected format like 'user@company.com'."
        )
    return cleaned


def validate_department(department: Any) -> str:
    """Validate a department name and return its canonical display name."""
    cleaned = _ensure_non_empty_string(department, "Department").lower()
    if cleaned not in VALID_DEPARTMENTS:
        allowed = ", ".join(VALID_DEPARTMENTS.values())
        raise InvalidEmployeeError(
            f"Invalid department '{department}'. Allowed departments: {allowed}."
        )
    return VALID_DEPARTMENTS[cleaned]


def validate_base_salary(base_salary: Any) -> float:
    """Validate that base salary is within allowed company bounds."""
    salary = _ensure_finite_number(base_salary, "Base salary")
    if salary < MIN_BASE_SALARY or salary > MAX_BASE_SALARY:
        raise InvalidEmployeeError(
            f"Base salary must be between {MIN_BASE_SALARY:,.2f} and "
            f"{MAX_BASE_SALARY:,.2f}, got {salary:,.2f}."
        )
    return round(salary, 2)


def validate_performance_rating(performance_rating: Any) -> int:
    """Validate that performance rating is an integer from 1 to 5."""
    rating = _ensure_strict_int(performance_rating, "Performance rating")
    if rating < MIN_PERFORMANCE_RATING or rating > MAX_PERFORMANCE_RATING:
        raise InvalidEmployeeError(
            f"Performance rating must be between {MIN_PERFORMANCE_RATING} and "
            f"{MAX_PERFORMANCE_RATING}, got {rating}."
        )
    return rating


def validate_years_of_experience(years_of_experience: Any) -> int:
    """Validate that years of experience is an integer from 0 to 50."""
    years = _ensure_strict_int(years_of_experience, "Years of experience")
    if years < MIN_EXPERIENCE_YEARS or years > MAX_EXPERIENCE_YEARS:
        raise InvalidEmployeeError(
            f"Years of experience must be between {MIN_EXPERIENCE_YEARS} and "
            f"{MAX_EXPERIENCE_YEARS}, got {years}."
        )
    return years


def validate_employee_data(
    employee_id: Any,
    name: Any,
    email: Any,
    department: Any,
    base_salary: Any,
    performance_rating: Any,
    years_of_experience: Any = 0,
) -> Employee:
    """Validate all employee fields and construct a normalized Employee object."""
    return Employee(
        employee_id=validate_employee_id(employee_id),
        name=validate_name(name),
        email=validate_email(email),
        department=validate_department(department),
        base_salary=validate_base_salary(base_salary),
        performance_rating=validate_performance_rating(performance_rating),
        years_of_experience=validate_years_of_experience(years_of_experience),
    )


def calculate_bonus(
    base_salary: Any,
    performance_rating: Any,
    years_of_experience: Any = 0,
) -> float:
    """Calculate total bonus from performance rating and years of experience.

    Bonus = base_salary * (rating_bonus_rate + capped_experience_bonus_rate).
    """
    validated_salary = validate_base_salary(base_salary)
    validated_rating = validate_performance_rating(performance_rating)
    validated_years = validate_years_of_experience(years_of_experience)

    rating_rate = BONUS_RATES_BY_RATING[validated_rating]
    experience_rate = min(
        validated_years * EXPERIENCE_BONUS_RATE_PER_YEAR,
        MAX_EXPERIENCE_BONUS_RATE,
    )
    total_bonus = validated_salary * (rating_rate + experience_rate)
    return round(total_bonus, 2)


def calculate_salary_breakdown(
    base_salary: Any,
    performance_rating: Any,
    years_of_experience: Any = 0,
    allowances: Any = 0.0,
    deductions: Any = 0.0,
) -> dict[str, float]:
    """Calculate gross and net salary components with full validation."""
    validated_salary = validate_base_salary(base_salary)
    validated_allowances = _ensure_finite_number(allowances, "Allowances")
    validated_deductions = _ensure_finite_number(deductions, "Deductions")

    if validated_allowances < 0:
        raise InvalidEmployeeError("Allowances cannot be negative.")
    if validated_deductions < 0:
        raise InvalidEmployeeError("Deductions cannot be negative.")

    bonus = calculate_bonus(
        base_salary=validated_salary,
        performance_rating=performance_rating,
        years_of_experience=years_of_experience,
    )
    gross_salary = round(validated_salary + bonus + validated_allowances, 2)

    if validated_deductions > gross_salary:
        raise InvalidEmployeeError(
            f"Deductions ({validated_deductions:,.2f}) cannot exceed "
            f"gross salary ({gross_salary:,.2f})."
        )

    net_salary = round(gross_salary - validated_deductions, 2)
    return {
        "base_salary": validated_salary,
        "bonus": bonus,
        "allowances": round(validated_allowances, 2),
        "deductions": round(validated_deductions, 2),
        "gross_salary": gross_salary,
        "net_salary": net_salary,
    }


class EmployeeManager:
    """In-memory service for managing employees and calculating payroll."""

    def __init__(self) -> None:
        self._employees: dict[str, Employee] = {}

    def add_employee(
        self,
        employee_id: Any,
        name: Any,
        email: Any,
        department: Any,
        base_salary: Any,
        performance_rating: Any,
        years_of_experience: Any = 0,
    ) -> Employee:
        """Validate and add a new employee to the registry."""
        employee = validate_employee_data(
            employee_id=employee_id,
            name=name,
            email=email,
            department=department,
            base_salary=base_salary,
            performance_rating=performance_rating,
            years_of_experience=years_of_experience,
        )
        if employee.employee_id in self._employees:
            raise DuplicateEmployeeError(
                f"Employee with ID '{employee.employee_id}' already exists."
            )
        self._employees[employee.employee_id] = employee
        return employee

    def get_employee(self, employee_id: Any) -> Employee:
        """Retrieve an existing employee by ID."""
        normalized_id = validate_employee_id(employee_id)
        if normalized_id not in self._employees:
            raise EmployeeNotFoundError(
                f"Employee with ID '{normalized_id}' was not found."
            )
        return self._employees[normalized_id]

    def list_employees(self, department: str | None = None) -> list[Employee]:
        """Return all employees, optionally filtered by department."""
        employees = list(self._employees.values())
        if department is None:
            return employees
        canonical_department = validate_department(department)
        return [emp for emp in employees if emp.department == canonical_department]

    def update_performance_rating(self, employee_id: Any, new_rating: Any) -> Employee:
        """Update an employee's performance rating after validation."""
        employee = self.get_employee(employee_id)
        validated_rating = validate_performance_rating(new_rating)
        employee.performance_rating = validated_rating
        return employee

    def remove_employee(self, employee_id: Any) -> Employee:
        """Remove and return an employee record by ID."""
        normalized_id = validate_employee_id(employee_id)
        if normalized_id not in self._employees:
            raise EmployeeNotFoundError(
                f"Employee with ID '{normalized_id}' was not found."
            )
        return self._employees.pop(normalized_id)

    def get_employee_payroll(
        self,
        employee_id: Any,
        allowances: Any = 0.0,
        deductions: Any = 0.0,
    ) -> dict[str, Any]:
        """Retrieve an employee's profile along with calculated salary breakdown."""
        employee = self.get_employee(employee_id)
        salary_details = calculate_salary_breakdown(
            base_salary=employee.base_salary,
            performance_rating=employee.performance_rating,
            years_of_experience=employee.years_of_experience,
            allowances=allowances,
            deductions=deductions,
        )
        return {
            "employee_id": employee.employee_id,
            "name": employee.name,
            "department": employee.department,
            **salary_details,
        }


def run_demo() -> None:
    """Run a concise CLI demonstration of valid and invalid employee operations."""
    manager = EmployeeManager()
    print("=== Employee Management System ===")

    alice = manager.add_employee(
        employee_id="EMP-101",
        name="Alice Johnson",
        email="alice.johnson@company.com",
        department="Engineering",
        base_salary=80_000,
        performance_rating=5,
        years_of_experience=4,
    )
    print(f"Added: {alice.employee_id} - {alice.name} ({alice.department})")

    payroll = manager.get_employee_payroll(
        "EMP-101", allowances=2_000, deductions=5_000
    )
    print(
        f"Payroll for {payroll['name']}: "
        f"Base=${payroll['base_salary']:,.2f}, "
        f"Bonus=${payroll['bonus']:,.2f}, "
        f"Net=${payroll['net_salary']:,.2f}"
    )

    # Demonstrate graceful error handling for invalid inputs
    try:
        manager.add_employee(
            employee_id="EMP-102",
            name="Bob Smith",
            email="invalid-email",
            department="Engineering",
            base_salary=-500,
            performance_rating=3,
        )
    except EmployeeManagementError as exc:
        print(f"Handled invalid input cleanly: {exc}")


if __name__ == "__main__":
    run_demo()
