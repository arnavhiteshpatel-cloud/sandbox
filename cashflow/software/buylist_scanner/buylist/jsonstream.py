"""Read one large array out of a JSON object one element at a time (standard library only).

Mana Pool's variants export is about 300 MB with about 600,000 rows. json.loads() would hold the whole text and then
turn all of it into Python objects (several GB). This reads the text in chunks from a file and hands each array
element to a callback, so memory holds only a small window of text plus the rows the caller keeps."""
from __future__ import annotations

import io
import json

_WS = " \t\n\r"
_DEC = json.JSONDecoder()
CHUNK = 1 << 20          # characters per read


class _Reader:
    def __init__(self, read):
        self._read, self.s, self.i, self.eof = read, "", 0, False

    def _fill(self) -> bool:
        if self.eof:
            return False
        chunk = self._read(CHUNK)
        if not chunk:
            self.eof = True
            return False
        self.s = self.s[self.i:] + chunk
        self.i = 0
        return True

    def peek(self) -> str:
        """Next non-whitespace character ('' at end of input), without consuming it."""
        while True:
            n = len(self.s)
            while self.i < n and self.s[self.i] in _WS:
                self.i += 1
            if self.i < n:
                return self.s[self.i]
            if not self._fill():
                return ""

    def expect(self, chars: str) -> str:
        c = self.peek()
        if not c or c not in chars:
            raise ValueError(f"malformed JSON: expected one of {chars!r}, got {c or 'end of input'!r}")
        self.i += 1
        return c

    def value(self):
        self.peek()
        while True:
            try:
                v, end = _DEC.raw_decode(self.s, self.i)
            except ValueError:
                if self._fill():          # the value may continue in the next chunk
                    continue
                raise
            if end >= len(self.s) and not self.eof and self._fill():
                continue                  # a number at the very end of the buffer may be cut short; re-read
            self.i = end
            return v


def each_item_file(fp, array_key: str, callback):
    """Call callback(element) for each element of the top-level `array_key` array of the JSON object in text file
    `fp`. Returns (other_top_level_keys: dict, array_found: bool). Raises ValueError on malformed input."""
    r = _Reader(fp.read)
    r.expect("{")
    other, found = {}, False
    if r.peek() == "}":
        r.i += 1
        return other, found
    while True:
        if r.peek() != '"':
            raise ValueError("malformed JSON: expected a key")
        key = r.value()
        r.expect(":")
        if key == array_key and r.peek() == "[":
            found = True
            r.i += 1
            if r.peek() == "]":
                r.i += 1
            else:
                while True:
                    callback(r.value())
                    if r.expect(",]") == "]":
                        break
        else:
            other[key] = r.value()
        if r.expect(",}") == "}":
            if r.peek():
                raise ValueError("malformed JSON: data after the closing brace")
            return other, found


def each_item(text: str, array_key: str, callback):
    """Same as each_item_file, for a string already in memory."""
    return each_item_file(io.StringIO(text), array_key, callback)
