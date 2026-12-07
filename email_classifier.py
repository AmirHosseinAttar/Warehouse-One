"""Rule-based fallback classifier used only in clearly labelled demo mode."""

import re
from models import Category, EmailAnalysis, Language, Urgency


def _extract(pattern: str, text: str) -> str | None:
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip(" .,;:()") if match else None


def classify_email_demo(email: str) -> EmailAnalysis:
    lower = email.lower()
    german = any(word in lower for word in ("guten tag", "hallo", "bestellung", "lieferung", "vielen dank", "bitte")) and not any(word in lower for word in ("hello", "hi,", "thank you"))
    language = Language.GERMAN if german else Language.ENGLISH

    if any(w in lower for w in ("refund", "rückerstattung", "erstattung", "money back")):
        category = Category.REFUND_REQUEST
    elif any(w in lower for w in ("return", "zurückschicken", "retoure", "zurückgeben")):
        category = Category.RETURN_REQUEST
    elif any(w in lower for w in ("damaged", "broken", "zerbrochen", "beschädigt", "defekt")):
        category = Category.PRODUCT_COMPLAINT
    elif any(w in lower for w in ("shipping", "delivery problem", "zugestellt", "paket nicht", "versandproblem")):
        category = Category.SHIPPING_PROBLEM
    elif any(w in lower for w in ("where is", "when will", "status", "wann", "warte", "tracking", "sendungsverfolgung")):
        category = Category.ORDER_STATUS
    else:
        category = Category.GENERAL_INQUIRY

    urgent = any(w in lower for w in ("urgent", "urgently", "asap", "dringend", "sofort", "zerbrochen", "beschädigt", "nicht erhalten"))
    urgency = Urgency.HIGH if urgent else (Urgency.LOW if category == Category.GENERAL_INQUIRY else Urgency.NORMAL)
    order = _extract(r"\b(WO-\d{4,})\b", email)
    customer_email = _extract(r"([\w.+-]+@[\w.-]+\.[A-Za-z]{2,})", email)
    customer_name = None
    if customer_email:
        prefix = email[:email.lower().find(customer_email.lower())].strip()
        name_match = re.search(r"([A-ZÄÖÜ][\wäöüß-]+(?:\s+[A-ZÄÖÜ][\wäöüß-]+){1,2})\s*[,.(]*$", prefix)
        candidate = name_match.group(1).strip() if name_match else re.split(r"[,\n?]", prefix)[-1].strip(" .()")
        candidate = re.sub(r"^(best,|regards,|many thanks,|viele grüße,|freundliche grüße|mit freundlichen grüßen)\s*", "", candidate, flags=re.I)
        if candidate and len(candidate.split()) <= 4 and not any(x in candidate.lower() for x in ("order", "bestellung", "hello", "hallo", "guten tag", "guten abend", "guten morgen")):
            customer_name = candidate

    issue_map = {
        Category.ORDER_STATUS: ("Der Kunde fragt nach dem Status einer Bestellung." if german else "The customer is asking for an order status update."),
        Category.SHIPPING_PROBLEM: ("Der Kunde meldet ein Problem mit der Zustellung." if german else "The customer reports a delivery problem."),
        Category.RETURN_REQUEST: ("Der Kunde möchte einen Artikel zurückgeben." if german else "The customer wants to return an item."),
        Category.REFUND_REQUEST: ("Der Kunde fragt nach einer Rückerstattung." if german else "The customer is asking about a refund."),
        Category.PRODUCT_COMPLAINT: ("Der Kunde meldet einen beschädigten oder mangelhaften Artikel." if german else "The customer reports a damaged or faulty product."),
        Category.GENERAL_INQUIRY: ("Der Kunde stellt eine allgemeine Produkt- oder Servicefrage." if german else "The customer has a general product or service question."),
    }
    action_map = {
        Category.ORDER_STATUS: ("Bestellstatus anhand der Bestellnummer prüfen." if german else "Check the order status using the order number."),
        Category.SHIPPING_PROBLEM: ("Zustellinformationen prüfen und den Versanddienstleister kontaktieren, falls nötig." if german else "Review delivery information and contact the carrier if needed."),
        Category.RETURN_REQUEST: ("Rückgabeberechtigung und geltende Rückgabeanweisungen prüfen." if german else "Verify return eligibility and applicable return instructions."),
        Category.REFUND_REQUEST: ("Retouren- und Erstattungsstatus prüfen; keine Erstattung ohne Prüfung zusagen." if german else "Check the return and refund status; do not promise a refund before verification."),
        Category.PRODUCT_COMPLAINT: ("Schadensmeldung prüfen und passende Lösung mit dem Kundenservice abstimmen." if german else "Review the damage report and agree on an appropriate support resolution."),
        Category.GENERAL_INQUIRY: ("Produktinformationen prüfen und die Frage beantworten." if german else "Verify product information and answer the question."),
    }
    return EmailAnalysis(customer_name=customer_name, customer_email=customer_email, order_number=order,
        language=language, main_issue=issue_map[category], category=category, urgency=urgency,
        required_human_action=action_map[category])
