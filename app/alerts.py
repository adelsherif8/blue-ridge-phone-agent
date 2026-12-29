"""Tell the office when a booking did not reach HubSpot.

The caller has already been told the visit is booked, so a silent CRM failure means nobody turns up.
ALERT_WEBHOOK_URL gets a small JSON post ({"text": ...}, the shape Slack and n8n webhooks accept).
The message carries the job id and visit time but no name, address or full phone number.
"""

from __future__ import annotations

import os

import httpx
from loguru import logger

from app.util import mask_phone


def _reason(error: Exception) -> str:
    """'POST /crm/v3/objects/contacts -> 401', never HubSpot's response body, which can echo caller details."""
    from app.crm import CRMError
    return str(error).split(": ")[0] if isinstance(error, CRMError) else type(error).__name__


async def crm_failed(job, error: Exception, transport: httpx.AsyncBaseTransport | None = None) -> bool:
    """Returns True if the alert was delivered. Never raises: an alert must not break the call."""
    text = (f"Booking {job.job_id} is NOT in HubSpot. Add it by hand: {job.date}, {job.window}, "
            f"{job.truck}, caller {mask_phone(job.phone)}. Reason: {_reason(error)}")
    logger.critical(text)
    url = os.getenv("ALERT_WEBHOOK_URL", "").strip()
    if not url:
        return False
    try:
        async with httpx.AsyncClient(timeout=10, transport=transport) as http:
            (await http.post(url, json={"text": text})).raise_for_status()
        return True
    except Exception as e:
        logger.critical(f"Alert for {job.job_id} could not be delivered: {type(e).__name__}")
        return False
