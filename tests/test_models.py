import pytest
from pydantic import ValidationError

from models import Category, EmailAnalysis, Language, Urgency, ProcessedEmail, validate_email_input


def valid_analysis(**overrides):
    data = dict(language=Language.ENGLISH, main_issue="Order status question", category=Category.ORDER_STATUS,
                urgency=Urgency.NORMAL, required_human_action="Check order status")
    data.update(overrides)
    return EmailAnalysis(**data)


def test_missing_customer_fields_are_allowed_and_null():
    result = valid_analysis()
    assert result.customer_name is None
    assert result.customer_email is None
    assert result.order_number is None


def test_invalid_customer_email_rejected():
    with pytest.raises(ValidationError):
        valid_analysis(customer_email="not-an-email")


def test_invalid_category_rejected():
    with pytest.raises(ValidationError):
        valid_analysis(category="Other")


@pytest.mark.parametrize("value", ["", "   ", "tiny"])
def test_empty_or_too_short_email_rejected(value):
    with pytest.raises(ValueError):
        validate_email_input(value)


def test_email_is_trimmed():
    assert validate_email_input("  Hello, this is a customer email.  ") == "Hello, this is a customer email."


def test_processed_email_defaults_to_unreviewed():
    record = ProcessedEmail(id="test", original_email="A customer email", analysis=valid_analysis(), response_draft="Draft")
    assert record.human_approved is False
    assert record.processed_at is not None
