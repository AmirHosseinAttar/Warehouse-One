from email_samples import SAMPLES, get_sample
from history import add_record, dashboard_metrics
from ai_engine import process_custom_email_demo, process_email
from email_classifier import classify_email_demo


def test_six_required_samples_exist_and_have_expected_results():
    assert len(SAMPLES) >= 6
    assert {s.expected_category for s in SAMPLES} >= {
        "Order Status", "Return Request", "Product Complaint", "Refund Request", "Shipping Problem", "General Inquiry"
    }
    assert all(s.expected_response.strip() for s in SAMPLES)


def test_all_six_scenarios_process_into_reviewable_records():
    for sample in SAMPLES:
        analysis = classify_email_demo(sample.email)
        record = process_email(sample.email, demo_sample_result=(analysis, sample.expected_response))
        assert record.original_email == sample.email
        assert record.analysis.category.value == sample.expected_category
        assert record.analysis.urgency.value == sample.expected_urgency
        assert record.response_draft == sample.expected_response
        assert record.human_approved is False


def test_sample_lookup():
    assert get_sample("return_en").expected_category == "Return Request"


def test_unknown_sample_fails_clearly():
    try:
        get_sample("missing")
    except KeyError:
        pass
    else:
        raise AssertionError("Expected unknown sample to raise KeyError")


def test_history_metrics_reflect_real_records():
    record = process_custom_email_demo(SAMPLES[0].email)
    history = add_record([], record)
    metrics = dashboard_metrics(history)
    assert metrics["total"] == 1
    assert metrics["order_status"] == 1
    assert metrics["high_priority"] == 0
