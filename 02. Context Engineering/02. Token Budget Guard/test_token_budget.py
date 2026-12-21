import pytest
from token_budget import (
    ContextBudgetExceededError,
    TokenBudget,
)


def test_max_input_tokens():
    budget = TokenBudget(
        total_tokens=7000,
        reserved_output_tokens=1000,
    )

    assert budget.max_input_tokens == 6000


def test_valid_input():
    budget = TokenBudget()

    budget.validate(5500)


def test_budget_boundary():
    budget = TokenBudget()

    budget.validate(6000)


def test_context_overflow():
    budget = TokenBudget()

    with pytest.raises(ContextBudgetExceededError):
        budget.validate(6001)


def test_invalid_configuration():
    with pytest.raises(ValueError):
        TokenBudget(
            total_tokens=1000,
            reserved_output_tokens=1000,
        )


def test_negative_input_tokens():
    budget = TokenBudget()

    with pytest.raises(ValueError):
        budget.validate(-1)
