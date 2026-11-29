"""Core FinMate EMI and simulated salary-slip check from the original agent."""
import math


def compute_emi(principal, annual_rate_percent, tenure_months):
    if principal <= 0 or tenure_months <= 0:
        return 0
    rate = annual_rate_percent / 1200.0
    if rate <= 0:
        return math.ceil(principal / tenure_months)
    factor = (1 + rate) ** tenure_months
    return round(principal * rate * factor / (factor - 1))


def salary_slip_passes(monthly_income, emi):
    return monthly_income > 0 and emi <= monthly_income * 0.5
