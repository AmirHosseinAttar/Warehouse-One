"""Validated domain models shared by the UI and processing pipeline."""

from datetime import datetime, timezone
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field, field_validator


class Category(str, Enum):
    ORDER_STATUS = "Order Status"
    SHIPPING_PROBLEM = "Shipping Problem"
    RETURN_REQUEST = "Return Request"
    REFUND_REQUEST = "Refund Request"
    PRODUCT_COMPLAINT = "Product Complaint"
    GENERAL_INQUIRY = "General Inquiry"


class Urgency(str, Enum):
    LOW = "Low"
    NORMAL = "Normal"
    HIGH = "High"


class Language(str, Enum):
    GERMAN = "German"
    ENGLISH = "English"


class EmailAnalysis(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    customer_name: str | None = None
    customer_email: str | None = None
    order_number: str | None = None
    language: Language
    main_issue: str = Field(min_length=3, max_length=500)
    category: Category
    urgency: Urgency
    required_human_action: str = Field(min_length=3, max_length=500)

    @field_validator("customer_email")
    @classmethod
    def validate_email_if_present(cls, value: str | None) -> str | None:
        if value is not None and ("@" not in value or "." not in value.rsplit("@", 1)[-1]):
            raise ValueError("Customer email must be a valid email address")
        return value


class ProcessedEmail(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    id: str
    original_email: str = Field(min_length=1)
    analysis: EmailAnalysis
    response_draft: str = Field(min_length=1)
    processing_mode: str = "Unspecified"
    processed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    human_approved: bool = False


def validate_email_input(email: str) -> str:
    cleaned = email.strip()
    if not cleaned:
        raise ValueError("Please enter a customer email before analyzing.")
    if len(cleaned) < 12:
        raise ValueError("The email is too short to analyze. Please provide the full message.")
    if len(cleaned) > 12000:
        raise ValueError("The email is too long. The maximum supported length is 12,000 characters.")
    return cleaned
