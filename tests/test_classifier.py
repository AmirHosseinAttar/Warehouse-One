import pytest

from email_classifier import classify_email_demo
from email_samples import SAMPLES


@pytest.mark.parametrize("sample", SAMPLES, ids=lambda s: s.key)
def test_sample_classification_matches_expected_category(sample):
    result = classify_email_demo(sample.email)
    assert result.category.value == sample.expected_category
    assert result.urgency.value == sample.expected_urgency
    assert result.language.value == sample.language


def test_missing_customer_details_are_not_invented():
    result = classify_email_demo("Hello, can you tell me more about your product range? Thank you for your help.")
    assert result.customer_name is None
    assert result.customer_email is None
    assert result.order_number is None


def test_customer_names_and_order_references_are_extracted_from_samples():
    for sample in SAMPLES:
        result = classify_email_demo(sample.email)
        assert result.customer_name, sample.key
        if sample.key != "product_question_en":
            assert result.order_number, sample.key
