"""A booking that never reaches HubSpot must reach a person."""

import json

import httpx

from app import alerts
from tests.test_crm import JOB, FakeHubSpot, booked_tools

REAL = alerts.crm_failed


def catch(monkeypatch, status=200):
    sent = []

    def handler(req):
        sent.append(json.loads(req.content)["text"])
        return httpx.Response(status)
    monkeypatch.setenv("ALERT_WEBHOOK_URL", "https://alerts.test/hook")
    monkeypatch.setattr(alerts, "crm_failed", lambda job, e: REAL(job, e, transport=httpx.MockTransport(handler)))
    return sent


async def test_a_failed_sync_alerts_the_office_without_caller_details(monkeypatch):
    sent = catch(monkeypatch)
    t, sync = booked_tools(FakeHubSpot(fail_first=99, fail_status=401))
    job_id = t.run("book_job", JOB)["job_id"]
    [res] = await sync.drain()
    assert res["ok"] is False and res["alerted"] is True
    [text] = sent
    assert job_id in text and "NOT in HubSpot" in text and "2-4" in text and "401" in text
    for private in ("Ana", "41 Laurel Drive", "8285550142", "fail\""):
        assert private not in text


async def test_a_good_sync_sends_nothing(monkeypatch):
    sent = catch(monkeypatch)
    t, sync = booked_tools(FakeHubSpot())
    t.run("book_job", JOB)
    [res] = await sync.drain()
    assert res["ok"] and sent == []


async def test_a_broken_or_missing_webhook_never_breaks_the_call(monkeypatch):
    catch(monkeypatch, status=500)
    t, sync = booked_tools(FakeHubSpot(fail_first=99, fail_status=401))
    t.run("book_job", JOB)
    [res] = await sync.drain()
    assert res["ok"] is False and res["alerted"] is False
    monkeypatch.delenv("ALERT_WEBHOOK_URL")
    t, sync = booked_tools(FakeHubSpot(fail_first=99, fail_status=401))
    t.run("book_job", JOB)
    [res] = await sync.drain()
    assert res["ok"] is False and res["alerted"] is False
