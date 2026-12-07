"""Warehouse One customer support assistant — Streamlit presentation layer."""

import logging

import streamlit as st

from ai_engine import AIProcessingError, process_custom_email_demo, process_email, test_provider_connection
from email_samples import SAMPLES, get_sample
from email_classifier import classify_email_demo
from history import add_record, dashboard_metrics
from models import ProcessedEmail
from config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
st.set_page_config(page_title="Warehouse One | Support Assistant", page_icon="📦", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#17243a; --muted:#66758b; --accent:#2864dc; --line:#e6ebf2; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.block-container { padding-top:2rem; padding-bottom:3rem; max-width:1440px; }
h1,h2,h3 { font-family:'Manrope',sans-serif; color:var(--ink); letter-spacing:-.035em; }
.eyebrow { color:#2864dc; font-size:.72rem; font-weight:700; letter-spacing:.13em; text-transform:uppercase; }
.hero { background:linear-gradient(115deg,#142944 0%,#203f69 100%); color:white; padding:1.55rem 1.8rem; border-radius:16px; margin-bottom:1.4rem; }
.hero h1 { color:white; margin:.25rem 0 .35rem; font-size:2rem; }
.hero p { color:#d5e0ef; margin:0; }
.metric { background:white; border:1px solid var(--line); border-radius:13px; padding:1rem 1.1rem; min-height:104px; }
.metric-label { color:#718096; font-size:.78rem; font-weight:600; }
.metric-value { color:#17243a; font-family:'Manrope',sans-serif; font-size:1.8rem; font-weight:800; margin-top:.3rem; }
.panel { background:white; border:1px solid var(--line); border-radius:14px; padding:1.15rem 1.25rem; }
.muted { color:#718096; font-size:.88rem; }
div[data-testid="stSidebar"] { border-right:1px solid var(--line); }
div.stButton > button[kind="primary"] { background:#2864dc; border-color:#2864dc; }
</style>
""", unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = []
if "current_record" not in st.session_state:
    st.session_state.current_record = None
if "email_text_value" not in st.session_state:
    st.session_state.email_text_value = ""
st.session_state.email_text = st.session_state.email_text_value
if "sample_choice_value" not in st.session_state:
    st.session_state.sample_choice_value = "— Choose a sample —"
st.session_state.sample_choice = st.session_state.sample_choice_value

history: list[ProcessedEmail] = st.session_state.history

with st.sidebar:
    st.markdown("## 📦 Warehouse One")
    st.caption("AI Customer Support Assistant")
    st.markdown("<span style='background:#fff3d8;color:#8a5a00;padding:4px 9px;border-radius:20px;font-size:11px;font-weight:700'>PROTOTYPE · FICTIONAL DATA</span>", unsafe_allow_html=True)
    st.divider()
    page = st.radio("Workspace", ["Dashboard", "Email Analyzer", "Email History", "About This Prototype"], label_visibility="collapsed", key="navigation_page")
    st.divider()
    st.caption("AI provider")
    provider = st.selectbox("Provider", ["OpenAI", "NVIDIA"], key="ai_provider")
    provider_key = settings.nvidia_api_key if provider == "NVIDIA" else settings.openai_api_key
    st.write("**Live AI ready**" if provider_key else "**Demo mode · API key missing**")
    if not provider_key:
        st.caption(f"Configure {'NVIDIA_API_KEY' if provider == 'NVIDIA' else 'OPENAI_API_KEY'} in your .env file to enable live processing.")
    if st.button("Test provider connection", disabled=not provider_key, use_container_width=True):
        with st.spinner(f"Testing {provider} connection…"):
            try:
                st.success(test_provider_connection(provider))
            except AIProcessingError as exc:
                st.error(str(exc))
    st.caption("No email is ever sent. All replies require human review.")

st.markdown("<div class='hero'><div class='eyebrow' style='color:#a9c8ff'>CUSTOMER OPERATIONS · PROTOTYPE</div><h1>AI Customer Support Assistant</h1><p>Turn incoming customer emails into structured insights and review-ready response drafts.</p></div>", unsafe_allow_html=True)


def metric(label: str, value: int, note: str) -> None:
    st.markdown(f"<div class='metric'><div class='metric-label'>{label}</div><div class='metric-value'>{value}</div><div class='muted'>{note}</div></div>", unsafe_allow_html=True)


def open_history_record(record_id: str) -> None:
    st.session_state.current_record = record_id
    st.session_state.history_target = record_id
    st.session_state.history_selected_id = record_id
    st.session_state.navigation_page = "Email History"


def clear_analyzer() -> None:
    st.session_state.email_text = ""
    st.session_state.email_text_value = ""
    st.session_state.sample_choice = "— Choose a sample —"
    st.session_state.sample_choice_value = "— Choose a sample —"
    st.session_state.current_record = None


def save_email_text() -> None:
    """Keep the editable email outside the lifecycle of the page's widget."""
    st.session_state.email_text_value = st.session_state.email_text


def load_selected_sample() -> None:
    """Load a sample only when the selection changes, preserving later edits."""
    selected_label = st.session_state.get("sample_choice", "— Choose a sample —")
    st.session_state.sample_choice_value = selected_label
    selected_key = next((s.key for s in SAMPLES if f"{s.title} · {s.language}" == selected_label), None)
    st.session_state.email_text = get_sample(selected_key).email if selected_key else ""
    st.session_state.email_text_value = st.session_state.email_text


def show_record(record: ProcessedEmail) -> None:
    a = record.analysis
    st.markdown("### Analysis")
    c1, c2, c3 = st.columns(3)
    c1.metric("Category", a.category.value)
    c2.metric("Urgency", a.urgency.value)
    c3.metric("Language", a.language.value)
    details = [
        ("Customer name", a.customer_name or "Unavailable"),
        ("Customer email", a.customer_email or "Unavailable"),
        ("Order number", a.order_number or "Unavailable"),
        ("Main issue", a.main_issue),
        ("Required human action", a.required_human_action),
    ]
    left, right = st.columns(2)
    for i, (label, value) in enumerate(details):
        with (left if i % 2 == 0 else right):
            st.markdown(f"**{label}**  \n{value}")
    st.divider()
    st.markdown("### Response draft")
    st.caption(f"Generated using: {record.processing_mode}")
    edited = st.text_area("Review and edit the response before use", value=record.response_draft,
                          height=220, key=f"draft_{record.id}")
    record.response_draft = edited
    st.markdown("**Copy response**")
    st.code(edited, language=None)
    st.caption("Use the copy icon on the draft block to copy the response.")
    st.warning("Human review required · Verify customer details, order information, and any proposed next steps before sending.")
    approved = st.checkbox("I have reviewed this draft and its extracted details", value=record.human_approved, key=f"approved_{record.id}")
    record.human_approved = approved
    st.caption("Review status: Reviewed" if approved else "Review status: Awaiting human review")


if page == "Dashboard":
    st.subheader("Support overview")
    st.caption("Live session metrics · Counts reflect emails processed in this browser session.")
    m = dashboard_metrics(history)
    cols = st.columns(5)
    for col, args in zip(cols, [("Emails processed", m["total"], "This session"), ("Order status", m["order_status"], "Requests"),
                                ("Return requests", m["returns"], "Requests"), ("Complaints", m["complaints"], "Product issues"),
                                ("High priority", m["high_priority"], "Needs attention")]):
        with col:
            metric(*args)
    st.markdown("### Recent activity")
    if history:
        for record in history[:6]:
            a = record.analysis
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 2, 1])
                c1.markdown(f"**{a.category.value}** · {a.customer_name or 'Unknown customer'}")
                c2.caption(f"{a.urgency.value} priority · {record.processed_at.astimezone().strftime('%H:%M:%S')}")
                c3.button("Open", key=f"dash_{record.id}", on_click=open_history_record, args=(record.id,))
    else:
        st.info("No emails processed yet. Open Email Analyzer and process a sample to populate this dashboard.")
    st.markdown("### Suggested workflow")
    st.write("1. Select a fictional sample or paste an incoming email.  2. Analyze and review extracted details.  3. Edit the response draft.  4. A support employee makes the final decision and handles communication outside this prototype.")

elif page == "Email Analyzer":
    st.subheader("Analyze a customer email")
    st.caption("Use a prepared fictional scenario or paste an email. Sample results are labelled as demo data.")
    sample_options = {"— Choose a sample —": None}
    sample_options.update({f"{s.title} · {s.language}": s.key for s in SAMPLES})
    selected_label = st.selectbox("Demonstration email", list(sample_options.keys()), key="sample_choice",
                                  on_change=load_selected_sample)
    selected_key = sample_options[selected_label]
    email_text = st.text_area("Incoming customer email", key="email_text", on_change=save_email_text, height=190,
                              placeholder="Paste the full customer email here…")
    live_sample = st.checkbox("Use live AI for the selected sample", value=False,
                              help="When enabled, the selected provider analyzes the editable email instead of using the prepared demo result.") if selected_key else False
    b1, b2 = st.columns([1, 1])
    with b1:
        analyze = st.button("Analyze email", type="primary", use_container_width=True)
    with b2:
        st.button("Clear", use_container_width=True, on_click=clear_analyzer)
    if analyze:
        try:
            if selected_key and not live_sample and email_text.strip() == get_sample(selected_key).email:
                # Prepared expected results are intentionally explicit and independently reviewable.
                sample = get_sample(selected_key)
                from models import EmailAnalysis, Category, Urgency, Language
                analysis = classify_email_demo(email_text)
                record = process_email(email_text, demo_sample_result=(analysis, sample.expected_response))
                record.processing_mode = "Prepared sample demo · expected scenario result"
            elif (not selected_key or live_sample) and (settings.nvidia_api_key if provider == "NVIDIA" else settings.openai_api_key):
                record = process_email(email_text, provider=provider)
            else:
                record = process_custom_email_demo(email_text)
            st.session_state.history = add_record(st.session_state.history, record)
            st.session_state.current_record = record.id
            st.success("Email processed. Review the analysis and response draft below.")
        except (AIProcessingError, ValueError) as exc:
            st.error(str(exc))
    current = next((x for x in st.session_state.history if x.id == st.session_state.current_record), None)
    if current:
        st.divider()
        show_record(current)

elif page == "Email History":
    st.subheader("Email history")
    st.caption("Stored in Streamlit session state only. History is cleared when the session resets.")
    if not history:
        st.info("Your processed emails will appear here.")
    else:
        record_ids = [r.id for r in history]
        records_by_id = {r.id: r for r in history}
        target_id = st.session_state.pop("history_target", None)
        target_index = record_ids.index(target_id) if target_id in records_by_id else 0
        def history_label(record_id: str) -> str:
            item = records_by_id[record_id]
            return f"{item.processed_at.astimezone().strftime('%H:%M:%S')} · {item.analysis.category.value} · {item.analysis.customer_name or 'Unknown'}"
        chosen_id = st.selectbox("Select a processed email", record_ids, index=target_index,
                                 format_func=history_label, key="history_selected_id")
        record = records_by_id[chosen_id]
        with st.expander("Original customer email", expanded=False):
            st.text(record.original_email)
        show_record(record)

else:
    st.subheader("About this prototype")
    st.write("Warehouse One is a fictional customer-support automation demonstration designed to show how AI can help a support team organize incoming email and prepare response drafts.")
    st.markdown("**What this prototype demonstrates**")
    st.write("- Bilingual German and English email analysis and categorization.\n- Extraction of customer and order details when present.\n- Urgency signals and suggested human actions.\n- Editable response drafts with a mandatory human review reminder.\n- Session-only dashboard and processing history.")
    st.markdown("**Data and integration boundaries**")
    st.write("All included customer names, email addresses, and order references are fictional. This application has no connection to Warehouse One systems, order databases, shipping providers, or mailboxes. It does not send emails or persist customer records.")
    st.markdown("**Future pilot discussion**")
    st.write("A paid pilot could connect an approved support inbox, order-management API, product catalogue, and helpdesk workflow. Before integration, the company would need to define access permissions, data-processing terms, retention rules, escalation policies, approved response language, and measurable baseline service metrics.")
    st.markdown("**Cost considerations**")
    st.write("The local demo requires no AI API spend. Live analysis uses the configured OpenAI API model and incurs usage charges based on model pricing and tokens consumed. Streamlit and the Python libraries are open-source; hosting, monitoring, and integration work may add costs.")
