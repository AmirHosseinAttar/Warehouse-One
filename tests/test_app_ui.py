from pathlib import Path

from streamlit.testing.v1 import AppTest

from email_samples import SAMPLES


def test_selected_email_edit_survives_unrelated_streamlit_reruns():
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=20).run()
    app.radio[0].set_value("Email Analyzer").run()

    sample_picker = next(widget for widget in app.selectbox if widget.key == "sample_choice")
    first_sample_label = next(option for option in sample_picker.options if SAMPLES[0].title in option)
    sample_picker.select(first_sample_label).run()
    assert next(widget for widget in app.text_area if widget.key == "email_text").value == SAMPLES[0].email

    edited_email = "Edited by the support agent; please check order WO-77777."
    next(widget for widget in app.text_area if widget.key == "email_text").set_value(edited_email).run()

    # Navigation triggers additional Streamlit reruns but must not reload the selected sample.
    app.radio[0].set_value("Dashboard").run()
    app.radio[0].set_value("Email Analyzer").run()
    assert next(widget for widget in app.text_area if widget.key == "email_text").value == edited_email

    # Selecting a different sample intentionally loads that sample's original text.
    sample_picker = next(widget for widget in app.selectbox if widget.key == "sample_choice")
    second_sample_label = next(option for option in sample_picker.options if SAMPLES[1].title in option)
    sample_picker.select(second_sample_label).run()
    assert next(widget for widget in app.text_area if widget.key == "email_text").value == SAMPLES[1].email
    assert not app.exception
