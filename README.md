# Warehouse One — AI Customer Support Assistant

A local Streamlit prototype demonstrating how a support team could classify incoming German and English customer emails, extract useful details, prioritize requests, and prepare editable response drafts for human review.

> **Prototype only.** All included customer data is fictional. This project is not affiliated with or integrated into Warehouse One. It does not access real orders, inventory, delivery systems, or mailboxes, and it never sends email.

## Features

- Paste a customer email or select one of six fictional German and English scenarios.
- Classify requests into Order Status, Shipping Problem, Return Request, Refund Request, Product Complaint, and General Inquiry.
- Extract customer name, email, order number, language, issue, urgency, and suggested human action. Missing values remain unavailable.
- Generate a response draft in the customer's language, with conservative wording when facts are missing.
- Edit drafts and explicitly mark human review status.
- Session dashboard and recent processing history.
- Preserve edits to selected sample emails and select history records by unique ID.
- Test the configured OpenAI or NVIDIA API connection from the sidebar; optionally run a selected sample through live AI.
- Clearly labelled prepared-sample and rule-based demo modes when no API key is configured.

## Technology

Python 3.11+, Streamlit, OpenAI Python SDK (also used for NVIDIA's compatible API), Pydantic v2, python-dotenv, and pytest. The project is compatible with Python 3.13 as well.

## Project structure

```text
warehouse_one_demo/
├── app.py                  # Streamlit interface
├── ai_engine.py            # Live AI orchestration and safe errors
├── config.py               # Environment configuration
├── email_classifier.py     # Rule-based demo classification
├── email_samples.py        # Six fictional bilingual scenarios
├── history.py              # Session history and dashboard metrics
├── models.py               # Pydantic domain models and validation
├── response_generator.py   # Conservative demo response drafts
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── DEMO_GUIDE.md
└── tests/
    ├── test_classifier.py
    ├── test_models.py
    └── test_samples.py
```

## Installation

Python 3.11 or newer is required.

```powershell
cd warehouse_one_demo
python -m venv .venv
```

Activate the environment in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env`. For a no-cost local demonstration, leave `OPENAI_API_KEY` empty. The six prepared samples use their expected fictional demo outcomes; custom pasted messages use the explicitly labelled rule-based demo classifier.

For live AI analysis, add an API key to `.env`:

```dotenv
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
# Optional: select NVIDIA in the app sidebar to use this provider
NVIDIA_API_KEY=
NVIDIA_MODEL=nvidia/nemotron-3.5-lightning-30b-a3b
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
APP_ENVIRONMENT=demo
```

Keep `.env` private; it is excluded by `.gitignore`. The API keys are used only by the backend and are never displayed in the interface or written to application logs. Select **OpenAI** or **NVIDIA** in the sidebar and use **Test provider connection** for a minimal live request. NVIDIA uses its OpenAI-compatible API endpoint; create a key through NVIDIA Build and configure `NVIDIA_API_KEY`. `NVIDIA_MODEL` and `NVIDIA_BASE_URL` can be changed for models and endpoints available to your NVIDIA account. Live processing calls the selected provider for structured analysis and a separate response draft. Provider usage is billed according to that provider's current model pricing and account terms. Check current pricing before enabling live calls. No API spend is incurred by the prepared demo mode.

## Run the application

```powershell
streamlit run app.py
```

Streamlit prints a local URL (normally `http://localhost:8501`). Open it in your browser. Select **Email Analyzer**, choose one of the six samples, and edit the incoming email if desired. The edit is retained until you choose another sample or clear the analyzer. Click **Analyze email** to use the prepared demo result, or select **Use live AI for the selected sample** to send the edited message to the selected provider. The output shows the mode used. Review and edit the draft before marking it reviewed.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub and sign in to [Streamlit Community Cloud](https://share.streamlit.io/).
2. Choose **Create app**, select this GitHub repository, branch `main`, and main file path `app.py`.
3. In the app's **Advanced settings → Secrets**, add the provider key you intend to use. For NVIDIA:

   ```toml
   NVIDIA_API_KEY = "your-nvidia-api-key"
   NVIDIA_MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
   NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
   APP_ENVIRONMENT = "demo"
   ```

   Or use `OPENAI_API_KEY` and optionally `OPENAI_MODEL` for OpenAI. Do not commit API keys or a local `.env` file. The app reads Streamlit Cloud Secrets and local environment variables, with environment variables taking precedence.
4. Deploy the app, then use **Test provider connection** in the sidebar before enabling live AI. Prepared sample scenarios work without an API key.

Use fictional customer information for demonstrations. A public Streamlit app is not an authenticated production support system; configure access controls before sharing it with a wider audience.

## Run tests

```powershell
python -m pytest -q
```

The tests cover all six scenario outcomes, model validation, missing customer data, invalid and empty input, both provider configurations, mocked live connection checks, API connection/410 error handling, and session history metrics. The sidebar connection test makes a real provider request when you click it; automated tests do not require API keys.

## Demo mode and live AI

- **Prepared sample demo:** Selecting a supplied scenario uses its prepared expected response and a rule-based extraction of the sample. It is labelled as prepared demo output, not live AI.
- **Rule-based custom demo:** With no API key, a pasted email is categorized using simple keyword rules. This is a functional fallback, not an AI model; its limitations should be explained during a client presentation.
- **Live AI:** With the selected provider's configured API key, custom messages are sent to its configured model for structured analysis and draft generation. For a selected sample, enable **Use live AI for the selected sample**. OpenAI and NVIDIA are supported. Output still requires human verification. Provider/network/validation errors are shown without silently switching to demo results.

## Security and privacy boundaries

- Use fictional data for demonstrations. Do not paste real customer data into a demo environment.
- Session history is held in Streamlit session state and is not written to a database. It disappears when the session resets.
- No automatic email sending, mailbox access, order lookup, or company-system integration exists.
- The application does not claim that a real order was checked or that a refund, replacement, or delivery date is confirmed.
- For a production pilot, add authentication, authorization, managed secrets, data minimization, retention/deletion controls, audit logging, rate limiting, monitoring, and a privacy/security review. Review applicable GDPR and data-processing obligations before using personal data.

## Known limitations

- The rule-based demo classifier is intentionally lightweight and can misclassify free-form messages. Use the supplied scenarios for a predictable presentation.
- Live model output can be imperfect; humans must verify extracted details and drafts.
- There is no persistence, multi-user workflow, inbox integration, order-management connector, or email delivery.
- The copy control provides an in-app copy instruction because browser clipboard permissions are not assumed.
- Product and company policies are not configured, so the assistant asks the support team to verify policy-dependent answers.

## Architecture decisions

The Streamlit app is a thin presentation layer. Pydantic models define validated data contracts. `ai_engine.py` coordinates live provider calls and explicit demo execution. Classification, response drafting, sample data, and session history live in separate modules so they can be reused by a future API or helpdesk integration. No database is introduced for a prototype whose requirement is session-only history.

## Business demonstration

See [DEMO_GUIDE.md](DEMO_GUIDE.md) for a client-facing walkthrough, future pilot scope, and the access and decisions needed from Warehouse One.
