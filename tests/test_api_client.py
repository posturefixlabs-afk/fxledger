import requests
import pytest

from fxledger.api.client import ApiClient
from fxledger.exceptions import ProviderError


class FakeResponse:
    def __init__(self, status, payload=None):
        self.status_code = status
        self.payload = payload
    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError("http error", response=self)
    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = 0
    def get(self, *args, **kwargs):
        self.calls += 1
        response = self.responses.pop(0)
        return response


def test_retries_server_error_then_succeeds():
    session = FakeSession([FakeResponse(503), FakeResponse(200, {"ok": True})])
    sleeps = []
    client = ApiClient(retries=1, backoff=0.1, session=session, sleeper=sleeps.append)
    assert client.get_json("https://example.test") == {"ok": True}
    assert session.calls == 2
    assert sleeps == [0.1]


def test_does_not_retry_client_error():
    session = FakeSession([FakeResponse(404)])
    client = ApiClient(retries=3, session=session, sleeper=lambda _: None)
    with pytest.raises(ProviderError):
        client.get_json("https://example.test")
    assert session.calls == 1


def test_rejects_non_object_json():
    session = FakeSession([FakeResponse(200, ["not", "an", "object"])])
    client = ApiClient(retries=0, session=session)
    with pytest.raises(ProviderError):
        client.get_json("https://example.test")
