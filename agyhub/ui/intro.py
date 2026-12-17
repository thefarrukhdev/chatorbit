"""The opening of the sky: everything arrives and settles into its place within the first seconds."""

import time
from typing import Optional

LENGTH = 2.8

_born: Optional[float] = None


def restart() -> None:
    global _born
    _born = None


def finish() -> None:
    """Treat the opening as already over, so every frame shows things in their places."""
    global _born
    _born = float('-inf')


def elapsed(now: float) -> float:
    """Seconds since the sky was first drawn; the clock starts at the first call."""
    global _born
    if _born is None:
        _born = now
    return LENGTH if _born == float('-inf') else now - _born


def seconds() -> Optional[float]:
    """Seconds since the sky first appeared; None if it has not, so there is no opening to play."""
    if _born is None:
        return None
    return LENGTH if _born == float('-inf') else time.time() - _born


def ramp(seconds: float, start: float, length: float) -> float:
    """0 before `start`, 1 after `start + length`, a straight line in between."""
    return max(0.0, min(1.0, (seconds - start) / length))


def settle(seconds: float, start: float, length: float) -> float:
    """Like ramp, but arriving gently: fast at first, slowing down as it reaches 1."""
    return 1 - (1 - ramp(seconds, start, length)) ** 3


def typed(text: str, seconds: float, start: float, rate: float = 45.0) -> str:
    """The first characters of `text` that have been typed `seconds` after the clock started."""
    return text[:int(max(0.0, seconds - start) * rate)]
