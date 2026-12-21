from dataclasses import dataclass


class ContextBudgetExceededError(ValueError):
    """Provide a specific, catchable error"""

    """Raised when a request exceeds its token budget."""


@dataclass(frozen=True)
class TokenBudget:
    """Store budget configuration"""

    total_tokens: int = 7000
    reserved_output_tokens: int = 1000

    def __post_init__(self) -> None:
        """Reject invalid configuration"""
        if self.total_tokens <= 0:
            raise ValueError("Total budget must be positive.")

        if not 0 < self.reserved_output_tokens < self.total_tokens:
            raise ValueError("Invalid output token reservation.")

    @property
    def max_input_tokens(self) -> int:
        """Calculate available input capacity"""
        return self.total_tokens - self.reserved_output_tokens

    def validate(self, input_tokens: int) -> None:
        """Enforce the budget"""
        if input_tokens < 0:
            raise ValueError("Input tokens cannot be negative.")

        if input_tokens > self.max_input_tokens:
            raise ContextBudgetExceededError(
                f"Input requires {input_tokens} tokens, "
                f"but only {self.max_input_tokens} are available."
            )
