from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import List, Dict, Any


@dataclass(frozen=True, slots=True)
class ResumeData:
    """Structured resume output."""

    name: str = ""
    email: str = ""
    skills: List[str] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        # dataclasses + slots + frozen: must use object.__setattr__
        if self.skills is None:
            object.__setattr__(self, "skills", [])

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
