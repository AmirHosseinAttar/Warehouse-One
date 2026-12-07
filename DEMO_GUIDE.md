# Warehouse One prototype — demonstration guide

## Suggested 7–10 minute walkthrough

1. **Business problem (1 minute).** Support teams receive repetitive order, delivery, return, refund, complaint, and product questions. Manually reading, categorizing, and preparing a first reply takes employee attention away from complex cases. This prototype explores assistance with those preparation steps.
2. **Proposed workflow (1 minute).** Open Email Analyzer and select a fictional sample. Edit the incoming email to demonstrate that sample selection does not overwrite the user's changes. Explain that the sample data is synthetic and that the app has no connection to Warehouse One systems.
3. **Classification and extraction (2 minutes).** Analyze the delayed German order example. Show the category, language, urgency, customer identity, order reference, issue summary, and suggested human action. Point out that missing information is shown as unavailable.
4. **Draft generation (2 minutes).** Show the German response draft, edit a sentence, and explain that the wording avoids claiming that an order has been checked or a delivery date confirmed. Repeat with the English return or refund example to show bilingual handling.
5. **Human review (1 minute).** Show the review reminder and approval checkbox. Explain that the employee remains responsible for checking facts, policies, and the final communication. The prototype cannot send email.
6. **Operational view (1 minute).** Return to Dashboard and Email History. Explain that the counters are computed from the current session's processed examples and reset with the session.
7. **Pilot discussion (1–2 minutes).** Describe the integrations and governance decisions that would be scoped before a real pilot.

## Optional live-provider demonstration

- In the sidebar, choose **OpenAI** or **NVIDIA** and click **Test provider connection**. This sends a minimal live request and may incur a small provider charge.
- The current demo environment has a configured NVIDIA key; configure `OPENAI_API_KEY` in `.env` before demonstrating OpenAI connectivity.
- To analyze a prepared scenario with the selected live provider, enable **Use live AI for the selected sample** before clicking **Analyze email**. Otherwise the six samples use deterministic prepared demo outcomes.
- If a provider key is unavailable or the API returns an error, explain the displayed error and continue with prepared demo mode. Never describe a prepared result as live AI output.

## Six prepared scenarios

| Scenario | Expected category | Expected urgency | Language |
|---|---|---|---|
| Delayed order WO-10482 | Order Status | Normal | German |
| Jacket return WO-20831 | Return Request | Normal | English |
| Damaged lamp WO-30917 | Product Complaint | High | German |
| Refund follow-up WO-41026 | Refund Request | Normal | English |
| Delivery marked received WO-51290 | Shipping Problem | High | German |
| Urban Daypack product question | General Inquiry | Low | English |

## Potential paid pilot scope

- Connect an approved shared support inbox or helpdesk queue with least-privilege access.
- Read order status from an approved order-management API and product facts from a maintained catalogue.
- Add company-approved return/refund policies, escalation rules, templates, and multilingual tone guidance.
- Route uncertain, high-priority, damaged-item, payment, and policy-sensitive cases to staff.
- Keep a human approval gate before any reply is sent; if sending is later considered, define a separate explicit authorization and audit trail.
- Evaluate with an agreed sample set and baseline metrics such as handling time, draft acceptance/edit rate, categorization accuracy, escalation quality, and customer satisfaction. Do not promise savings before measuring them.

## Information and access needed from Warehouse One

- A process owner and support-team representatives to map the current workflow and escalation paths.
- Approved and anonymized example emails with expected labels and outcomes for evaluation.
- Category definitions, urgency criteria, response tone, approved templates, and current return/refund/shipping policies.
- Technical documentation and sandbox credentials for the chosen helpdesk, order system, and product catalogue, with least-privilege scopes.
- Security, privacy, retention, data residency, GDPR, and data-processing requirements, including approval of any external AI provider.
- Success metrics, baseline measurement approach, pilot users, and acceptance criteria.

## Cost conversation

The local prepared demo has no model API usage cost. Live AI incurs variable provider charges based on model and token usage; hosting, integration, monitoring, support, and security work are additional pilot costs. Confirm current provider pricing and estimate volume before agreeing a budget.
