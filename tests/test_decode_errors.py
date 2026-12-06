"""`decode` reports every bad input as `ValueError`, the one failure type it documents.

Through 0.2.0, valid JSON of the wrong shape escaped as `TypeError` or
`AttributeError` (issue #3), so a caller catching `ValueError` crashed instead.
"""
import pytest

from nodus_protocol import EventEnvelope, RequestEnvelope, ResponseEnvelope, decode


@pytest.mark.parametrize("raw", ["[1]", "5", '"x"', "null", "true", "1.5"])
def test_non_object_json_is_a_value_error(raw):
    with pytest.raises(ValueError, match="expected a JSON object"):
        decode(raw)


@pytest.mark.parametrize("type_value", ["[1]", "{}", "1", "null"])
def test_a_non_string_type_is_a_value_error(type_value):
    with pytest.raises(ValueError, match="Unknown envelope _type"):
        decode('{"_type": %s}' % type_value)


@pytest.mark.parametrize(
    "raw, named",
    [
        ('{"_type": "request", "id": "r1"}', ["'method'", "'params'"]),
        ('{"_type": "response", "id": "r1"}', ["'ok'"]),
        ('{"_type": "event"}', ["'event_type'", "'payload'"]),
    ],
)
def test_a_missing_required_field_is_a_value_error_naming_it(raw, named):
    with pytest.raises(ValueError, match="missing required field") as info:
        decode(raw)
    for field in named:
        assert field in str(info.value)


def test_a_bad_timestamp_is_a_value_error():
    with pytest.raises(ValueError):
        decode('{"_type": "event", "event_type": "e", "payload": {}, "timestamp": "nope"}')


def test_optional_fields_may_still_be_omitted():
    assert isinstance(decode('{"_type": "request", "id": "r1", "method": "m", "params": {}}'), RequestEnvelope)
    assert isinstance(decode('{"_type": "response", "id": "r1", "ok": true}'), ResponseEnvelope)
    assert isinstance(decode('{"_type": "event", "event_type": "e", "payload": {}}'), EventEnvelope)
