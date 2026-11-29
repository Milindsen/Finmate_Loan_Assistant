"""Original FinMate credit, limit and affordability rules on fictional fixtures."""
from agents.document_verification_agent import salary_slip_passes


def evaluate(profile, amount, emi):
    if profile["credit_score"] < 700:
        return "declined", "The fictional score is below the simulator minimum of 700."
    limit = profile["limit"]
    if amount <= limit:
        return "approved", "The request fits this fictional profile's pre-approved limit."
    if amount > 2 * limit:
        return "declined", "The request exceeds twice the simulated pre-approved limit."
    if salary_slip_passes(profile["monthly_income"], emi):
        return "approved", "The simulated income check passed for the extended amount."
    return "declined", "The simulated instalment exceeds half this profile's monthly income."
