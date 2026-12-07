"""Conservative response drafting without inventing company policies or facts."""

from models import EmailAnalysis, Language, Category


def generate_response_demo(analysis: EmailAnalysis) -> str:
    if analysis.language == Language.GERMAN:
        greeting = f"Guten Tag {analysis.customer_name}," if analysis.customer_name else "Guten Tag,"
        issue = {
            Category.ORDER_STATUS: "Es tut uns leid, dass Sie noch auf Ihre Bestellung warten.",
            Category.SHIPPING_PROBLEM: "Es tut uns leid, dass es ein Problem mit der Zustellung gibt.",
            Category.RETURN_REQUEST: "Vielen Dank für Ihre Rückgabeanfrage.",
            Category.REFUND_REQUEST: "Vielen Dank für Ihre Nachfrage zur Rückerstattung.",
            Category.PRODUCT_COMPLAINT: "Es tut uns sehr leid, dass es ein Problem mit Ihrem Artikel gibt.",
            Category.GENERAL_INQUIRY: "Vielen Dank für Ihr Interesse und Ihre Nachricht.",
        }[analysis.category]
        detail = f" zu Ihrer Bestellung {analysis.order_number}" if analysis.order_number else ""
        return f"{greeting}\n\n{issue} Unser Support-Team wird Ihr Anliegen{detail} prüfen und sich mit weiteren Informationen bei Ihnen melden.\n\nVielen Dank für Ihre Geduld.\nFreundliche Grüße\nKundenservice"
    greeting = f"Hello {analysis.customer_name}," if analysis.customer_name else "Hello,"
    issue = {
        Category.ORDER_STATUS: "We're sorry that you're still waiting for your order.",
        Category.SHIPPING_PROBLEM: "We're sorry to hear that there's a delivery problem.",
        Category.RETURN_REQUEST: "Thank you for contacting us about your return request.",
        Category.REFUND_REQUEST: "Thank you for following up about your refund.",
        Category.PRODUCT_COMPLAINT: "We're sorry to hear that there's a problem with your item.",
        Category.GENERAL_INQUIRY: "Thank you for your message and your interest.",
    }[analysis.category]
    detail = f" for order {analysis.order_number}" if analysis.order_number else ""
    return f"{greeting}\n\n{issue} Our support team will review your request{detail} and get back to you with further information.\n\nThank you for your patience.\nKind regards,\nCustomer Support"
