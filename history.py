"""Session-local history helpers; no persistence is performed."""

from models import ProcessedEmail


def add_record(history: list[ProcessedEmail], record: ProcessedEmail) -> list[ProcessedEmail]:
    return [record, *history]


def dashboard_metrics(history: list[ProcessedEmail]) -> dict[str, int]:
    return {
        "total": len(history),
        "order_status": sum(x.analysis.category.value == "Order Status" for x in history),
        "returns": sum(x.analysis.category.value == "Return Request" for x in history),
        "complaints": sum(x.analysis.category.value == "Product Complaint" for x in history),
        "high_priority": sum(x.analysis.urgency.value == "High" for x in history),
    }
