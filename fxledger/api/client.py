"""Small HTTP JSON client with bounded retries for transient failures."""
import os
import time

import requests

from fxledger.exceptions import ProviderError


class ApiClient:
    def __init__(self, timeout=None, retries=None, backoff=None, session=None, sleeper=None):
        self.timeout = float(timeout if timeout is not None else os.getenv("FXLEDGER_TIMEOUT", "10"))
        self.retries = int(retries if retries is not None else os.getenv("FXLEDGER_RETRIES", "2"))
        self.backoff = float(backoff if backoff is not None else os.getenv("FXLEDGER_BACKOFF", "0.5"))
        if self.timeout <= 0 or self.retries < 0 or self.backoff < 0:
            raise ValueError("timeout must be positive; retries and backoff cannot be negative")
        self.session = session or requests.Session()
        self.sleeper = sleeper or time.sleep

    def get_json(self, url, params=None):
        last_error = None
        for attempt in range(self.retries + 1):
            try:
                response = self.session.get(url, params=params, timeout=self.timeout)
                status = response.status_code
                if status == 429 or status >= 500:
                    raise requests.HTTPError(f"transient HTTP status {status}", response=response)
                response.raise_for_status()
                try:
                    payload = response.json()
                except ValueError as exc:
                    raise ProviderError("provider returned malformed JSON") from exc
                if not isinstance(payload, dict):
                    raise ProviderError("provider response must be a JSON object")
                return payload
            except ProviderError:
                raise
            except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as exc:
                last_error = exc
                status = getattr(getattr(exc, "response", None), "status_code", None)
                transient = status is None or status == 429 or status >= 500
                if not transient or attempt >= self.retries:
                    break
                self.sleeper(self.backoff * (2 ** attempt))
            except requests.RequestException as exc:
                last_error = exc
                if attempt >= self.retries:
                    break
                self.sleeper(self.backoff * (2 ** attempt))
        raise ProviderError(f"market-data request failed: {last_error}") from last_error
