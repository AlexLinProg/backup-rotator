from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class JobResult:
    name: str
    ok: bool = False
    archive: Path | None = None
    size: int = 0
    files: int = 0
    seconds: float = 0.0
    removed: list[Path] = field(default_factory=list)
    error: str = ""


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def format_report(results, started=None):
    started = started or datetime.now()
    lines = [f"backup report {started:%Y-%m-%d %H:%M}"]
    width = max((len(r.name) for r in results), default=0)
    for r in results:
        if r.ok:
            lines.append(
                f"{r.name:<{width}}  ok    {r.archive.name}, {human_size(r.size)}, "
                f"{r.files} files, {r.seconds:.1f}s, removed {len(r.removed)} old"
            )
        else:
            lines.append(f"{r.name:<{width}}  FAIL  {r.error}")
    ok = sum(r.ok for r in results)
    lines.append(f"total: {ok} ok, {len(results) - ok} failed")
    return "\n".join(lines) + "\n"
