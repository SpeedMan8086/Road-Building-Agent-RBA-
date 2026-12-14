"""Load pinned, read-only governing documents. Not an authorization system."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from rba._doctrine_pins import DOCUMENT_PINS

NORTH_STAR_VERSION = "1.0.0"


class DoctrineError(ValueError):
    """Required doctrine is unavailable or differs from the reviewed baseline."""


@dataclass(frozen=True)
class DoctrineDocument:
    path: str
    sha256: str
    text: str


@dataclass(frozen=True)
class Doctrine:
    version: str
    documents: tuple[DoctrineDocument, ...]


def load_doctrine(repository: Path) -> Doctrine:
    """Validate every fixed document against pins shipped with the harness.

    No caller-supplied manifest, approval, document name or expected hash is
    accepted. Revalidate on every tool invocation. This assumes trusted harness
    code and an OS-protected repository; it is not race-proof file isolation.
    """
    try:
        root = repository.resolve(strict=True)
        if not root.is_dir():
            raise DoctrineError("Doctrine repository must be a directory")
        documents = []
        for relative, expected in DOCUMENT_PINS:
            path = root
            for part in Path(relative).parts:
                path = path / part
                if path.is_symlink() or path.is_junction():
                    raise DoctrineError(f"Linked doctrine path denied: {relative}")
            if not path.resolve(strict=True).is_relative_to(root):
                raise DoctrineError(f"Doctrine path escapes repository: {relative}")
            if not path.is_file():
                raise DoctrineError(f"Doctrine is not a file: {relative}")
            content = path.read_bytes()
            digest = sha256(content).hexdigest()
            if digest != expected:
                raise DoctrineError(f"Doctrine integrity mismatch: {relative}")
            text = content.decode("utf-8")
            if relative == "NORTH_STAR.md":
                if f"Version: {NORTH_STAR_VERSION}" not in text.splitlines():
                    raise DoctrineError("Unsupported North Star version")
            documents.append(DoctrineDocument(relative, digest, text))
        return Doctrine(NORTH_STAR_VERSION, tuple(documents))
    except (OSError, UnicodeError, RuntimeError) as exc:
        raise DoctrineError("Doctrine unavailable or unreadable") from exc
