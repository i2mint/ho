"""What an ``error_handler`` returns is the result, as its documentation says."""

import pytest

from ho import route_to_func


class _Response:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload
        self.text = str(payload)
        self.headers = {"Content-Type": "application/json"}

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


class _Session:
    def __init__(self, response):
        self.response = response

    def get(self, **kwargs):
        return self.response


def _readme_handler(response, exception=None):  # the README's example
    if exception:
        return {"error": str(exception)}
    if response.status_code >= 400:
        return {"error": response.text}
    return response


def _func(status_code, payload, **kwargs):
    session = _Session(_Response(status_code, payload))
    return route_to_func("http://example.com/{thing}", session=session, **kwargs)


def test_a_value_returned_for_an_error_status_is_the_result():
    func = _func(404, {"detail": "nope"}, error_handler=_readme_handler)
    assert func("x") == {"error": "{'detail': 'nope'}"}


def test_returning_the_response_goes_on_to_the_egress():
    func = _func(200, {"ok": True}, error_handler=_readme_handler)
    assert func("x") == {"ok": True}


def test_returning_none_goes_on_to_the_egress():
    func = _func(200, {"ok": True}, error_handler=lambda response, exception=None: None)
    assert func("x") == {"ok": True}


def test_the_default_handler_still_raises_for_an_error_status():
    func = _func(500, {"detail": "boom"})
    with pytest.raises(RuntimeError, match="HTTP 500"):
        func("x")
