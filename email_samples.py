"""Fictional bilingual examples for safe product demonstrations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class EmailSample:
    key: str
    title: str
    language: str
    email: str
    expected_category: str
    expected_urgency: str
    expected_response: str


SAMPLES = [
    EmailSample("delayed_order_de", "Verspätete Bestellung", "German",
        "Guten Tag, ich warte seit über einer Woche auf meine Bestellung WO-10482. Können Sie mir sagen, wann sie ankommt? Viele Grüße, Lena Fischer (lena.fischer@example.com)",
        "Order Status", "Normal", "Guten Tag Frau Fischer,\n\nvielen Dank für Ihre Nachricht. Es tut uns leid, dass Sie noch auf Ihre Bestellung warten. Unser Support-Team prüft den aktuellen Status Ihrer Bestellung WO-10482 und meldet sich mit weiteren Informationen bei Ihnen.\n\nVielen Dank für Ihre Geduld.\nFreundliche Grüße\nKundenservice"),
    EmailSample("return_en", "Product return request", "English",
        "Hello, I would like to return the jacket from order WO-20831. It doesn't fit me. Please let me know how to proceed. Best, Oliver Reed (oliver.reed@example.com)",
        "Return Request", "Normal", "Hello Oliver,\n\nThank you for contacting us. We're sorry the jacket wasn't the right fit. Our support team will review your return request for order WO-20831 and provide the applicable return instructions.\n\nKind regards,\nCustomer Support"),
    EmailSample("damaged_de", "Beschädigter Artikel", "German",
        "Hallo, heute ist mein Paket angekommen, aber die Lampe ist leider zerbrochen. Die Bestellnummer ist WO-30917. Ich bin sehr enttäuscht und bitte um Hilfe. Viele Grüße, Markus Weber (markus.weber@example.com)",
        "Product Complaint", "High", "Guten Tag Herr Weber,\n\nes tut uns sehr leid, dass Ihre Lampe beschädigt angekommen ist. Wir verstehen Ihre Enttäuschung. Unser Support-Team wird den Schaden und Ihre Bestellung WO-30917 prüfen und sich mit den nächsten Schritten bei Ihnen melden.\n\nVielen Dank, dass Sie uns informiert haben.\nFreundliche Grüße\nKundenservice"),
    EmailSample("refund_en", "Refund follow-up", "English",
        "Hi, I returned my shoes two weeks ago and would like to know when I can expect my refund. My order is WO-41026. Thanks, Maya Patel (maya.patel@example.com)",
        "Refund Request", "Normal", "Hello Maya,\n\nThank you for following up. We understand you'd like an update on the refund for order WO-41026. Our support team will check the return and refund status and get back to you with an update.\n\nKind regards,\nCustomer Support"),
    EmailSample("shipping_de", "Lieferproblem", "German",
        "Guten Abend, laut Sendungsverfolgung wurde mein Paket zugestellt, aber ich habe nichts erhalten. Bestellung WO-51290. Können Sie das bitte dringend klären? Tom Schneider, tom.schneider@example.com",
        "Shipping Problem", "High", "Guten Abend Herr Schneider,\n\nes tut uns leid, dass Sie Ihr Paket nicht erhalten haben, obwohl es als zugestellt angezeigt wird. Unser Support-Team wird den Versandstatus Ihrer Bestellung WO-51290 prüfen und den Vorgang untersuchen. Wir melden uns so bald wie möglich mit weiteren Informationen.\n\nFreundliche Grüße\nKundenservice"),
    EmailSample("product_question_en", "Product question", "English",
        "Hello, could you tell me whether the Urban Daypack is suitable as carry-on luggage and what material it is made from? Thank you, Sophie Grant (sophie.grant@example.com)",
        "General Inquiry", "Low", "Hello Sophie,\n\nThank you for your interest in the Urban Daypack. We don't have verified product specifications available in this demonstration, so our support team will confirm the material and carry-on suitability for you.\n\nKind regards,\nCustomer Support"),
]


def get_sample(key: str) -> EmailSample:
    for sample in SAMPLES:
        if sample.key == key:
            return sample
    raise KeyError(f"Unknown sample: {key}")
