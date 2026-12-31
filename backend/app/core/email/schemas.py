from pydantic import BaseModel, EmailStr, Field


class MailMessage(BaseModel):
    recipient: EmailStr
    subject: str = Field(min_length=1, max_length=255)
    body: str = Field(min_length=1)
    html_body: str | None = None