"""Read one large array out of a JSON object one element at a time (standard library only).

Mana Pool's variants export is about 300 MB with ~600,000 rows. json.loads() would turn all of it into Python
objects (several GB); this walks the text and hands each array element to a callback, so only the rows the
caller keeps stay in memory."""
from __future__ import annotations

import json

_WS = " \t\n\r"
_DEC = json.JSONDecoder()


def _skip(t: str, i: int) -> int:
    n = len(t)
    while i < n and t[i] in _WS:
        i += 1
    return i


def _expect(t: str, i: int, chars: str) -> str:
    if i >= len(t) or t[i] not in chars:
        got = t[i] if i < len(t) else "end of input"
        raise ValueError(f"malformed JSON at {i}: expected one of {chars!r}, got {got!r}")
    return t[i]


def each_item(text: str, array_key: str, callback):
    """Call callback(element) for each element of the top-level `array_key` array.
    Returns (other_top_level_keys: dict, array_found: bool)."""
    i = _skip(text, 0)
    _expect(text, i, "{")
    i = _skip(text, i + 1)
    other, found = {}, False
    if text[i:i + 1] == "}":
        return other, found
    while True:
        _expect(text, i, '"')
        key, i = _DEC.raw_decode(text, i)
        i = _skip(text, i)
        _expect(text, i, ":")
        i = _skip(text, i + 1)
        if key == array_key and text[i:i + 1] == "[":
            found = True
            i = _skip(text, i + 1)
            if text[i:i + 1] == "]":
                i += 1
            else:
                while True:
                    obj, i = _DEC.raw_decode(text, i)
                    callback(obj)
                    i = _skip(text, i)
                    if _expect(text, i, ",]") == "]":
                        i += 1
                        break
                    i = _skip(text, i + 1)
        else:
            other[key], i = _DEC.raw_decode(text, i)
        i = _skip(text, i)
        if _expect(text, i, ",}") == "}":
            return other, found
        i = _skip(text, i + 1)
