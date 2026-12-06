"""`decode` refuses a request written for a wire version this side does not accept.

`is_compatible` existed from 0.1.0 and nothing called it: `decode` and
nodus-gateway accepted any `protocol_version`, so the allowlist enforced nothing.
The check now lives in `decode`, the one function every receiver already calls,
and nodus-gateway turns its `ValueError` into a `"Parse error"` reply.
"""
import json

import pytest

from nodus_protocol import PROTOCOL_VERSION, RequestEnvelope, decode, encode, is_compatible


def _request(**fields):
    data = {"_type": "request", "id": "r1", "method": "m", "params": {}}
    data.update(fields)
    return json.dumps(data)


def test_the_rule_is_an_allowlist_not_a_major_version():
    # The 0.1.0 docs promised "same major is compatible"; the code never did.
    assert is_compatible("1.0") is True
    assert is_compatible("1.1") is False
    assert is_compatible("2.0") is False


@pytest.mark.parametrize("version", ["1.1", "2.0", "", "0.9"])
def test_decode_refuses_an_unaccepted_version(version):
    with pytest.raises(ValueError, match="Unsupported protocol_version"):
        decode(_request(protocol_version=version))


@pytest.mark.parametrize("version", [1.0, None, ["1.0"]])
def test_decode_refuses_a_version_that_is_not_a_string(version):
    with pytest.raises(ValueError, match="Unsupported protocol_version"):
        decode(_request(protocol_version=version))


def test_an_accepted_version_decodes():
    assert decode(_request(protocol_version="1.0")).protocol_version == "1.0"


def test_a_request_without_a_version_is_read_as_the_current_one():
    assert decode(_request()).protocol_version == PROTOCOL_VERSION


def test_what_encode_writes_decode_accepts():
    env = RequestEnvelope(id="r1", method="m", params={})
    assert env.protocol_version == PROTOCOL_VERSION
    assert decode(encode(env)).protocol_version == PROTOCOL_VERSION


def test_responses_and_events_carry_no_version_and_are_unaffected():
    assert decode(json.dumps({"_type": "response", "id": "r1", "ok": True})).ok is True
    assert decode(json.dumps({"_type": "event", "event_type": "e", "payload": {}})).payload == {}
