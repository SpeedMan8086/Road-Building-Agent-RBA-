"""Fixed typed read-only tool boundary; mutation is unconditionally denied."""

from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from rba.doctrine import load_doctrine


class ToolDenied(ValueError):
    """Request is outside the ENG-001 read-only allowlist."""


class ToolName(str, Enum):
    DOCTRINE_SUMMARY = "doctrine.summary"


@dataclass(frozen=True)
class ToolRequest:
    name: ToolName


@dataclass(frozen=True)
class DoctrineSummary:
    north_star_version: str
    document_hashes: tuple[tuple[str, str], ...]
    mutation_enabled: bool = False


def dispatch(request: ToolRequest, *, repository: Path) -> DoctrineSummary:
    """No callbacks, arbitrary code, shell, bpy, approvals or write tools.

    Runtime checks supplement annotations: even a raw string or forged request
    object is denied. Repository is trusted host configuration, not tool input.
    """
    if type(request) is not ToolRequest or type(request.name) is not ToolName:
        raise ToolDenied("Only typed allowlisted read-only requests are permitted")
    if request.name is not ToolName.DOCTRINE_SUMMARY:
        raise ToolDenied("Tool is not allowlisted; mutations are disabled")
    doctrine = load_doctrine(repository)
    return DoctrineSummary(
        doctrine.version,
        tuple((document.path, document.sha256) for document in doctrine.documents),
    )
