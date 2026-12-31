from typing import Annotated

from fastapi import Depends, Request

from app.core.email.client import MailClient


def get_mail_client(request: Request) -> MailClient:
    return request.app.state.mail_client


MailClientDep = Annotated[
    MailClient,
    Depends(get_mail_client),
]