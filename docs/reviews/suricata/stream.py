"""Check one known eight-byte range using synthetic relative offsets."""
from marker import WORD, contains_marker


def inspect_range(parts):
    """All parts belong to the same flow and direction, within our window."""
    slots = [None] * len(WORD)
    for start, data in parts:
        if start < 0 or start + len(data) > len(slots):
            raise ValueError("outside the teaching window")
        for offset, byte in enumerate(data, start):
            if slots[offset] is not None and slots[offset] != byte:
                return "conflict"
            slots[offset] = byte
    if None in slots:
        return "incomplete"
    return "match" if contains_marker(bytes(slots)) else "different"


def check():
    left = (0, b"cap")
    right = (3, b"stone")
    if any(contains_marker(data) for _, data in (left, right)):
        raise AssertionError("neither individual segment should match")
    cases = [
        ("ordered", [left, right], "match"),
        ("late prefix", [right, left], "match"),
        ("repeat", [left, left, right], "match"),
        ("missing s", [left, (4, b"tone")], "incomplete"),
        ("filled later", [left, (4, b"tone"), (3, b"s")], "match"),
        ("different", [left, (3, b"Stone")], "different"),
        ("conflict", [left, right, (3, b"x")], "conflict"),
    ]
    for name, parts, expected in cases:
        result = inspect_range(parts)
        if result != expected:
            raise AssertionError((name, expected, result))
        print(f"{name:16} {result}")

    # Each of seven internal byte boundaries is either cut or left intact.
    for mask in range(128):
        bounds = [0] + [i for i in range(1, 8) if mask & (1 << (i - 1))] + [8]
        parts = [(a, WORD[a:b]) for a, b in zip(bounds, bounds[1:])]
        for order in (parts, reversed(parts)):
            if inspect_range(order) != "match":
                raise AssertionError((mask, parts))
    print("7 cases and 128 partitions in both orders passed")


if __name__ == "__main__":
    check()
