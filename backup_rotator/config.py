import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


class ConfigError(Exception):
    pass


@dataclass
class Job:
    name: str
    source: Path
    exclude: list[str] = field(default_factory=list)
    keep: int | None = None


@dataclass
class Config:
    dest: Path
    jobs: list[Job]
    keep: int = 7
    report_file: Path | None = None


def load_config(path):
    path = Path(path)
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
    except FileNotFoundError:
        raise ConfigError(f"config not found: {path}")
    except tomllib.TOMLDecodeError as e:
        raise ConfigError(f"bad toml in {path}: {e}")

    if not isinstance(data.get("dest"), str) or not data["dest"]:
        raise ConfigError("dest is missing or not a string")
    dest = Path(data["dest"]).expanduser()

    keep = _check_keep(data.get("keep", 7), "keep")

    jobs = []
    seen = set()
    for i, item in enumerate(data.get("job", []), 1):
        name, source = item.get("name"), item.get("source")
        if not isinstance(name, str) or not isinstance(source, str) or not name or not source:
            raise ConfigError(f"job #{i} needs name and source")
        exclude = item.get("exclude", [])
        if not isinstance(exclude, list) or not all(isinstance(x, str) for x in exclude):
            raise ConfigError(f"exclude in job {name!r} must be a list of strings")
        # name goes into file names, so keep it simple
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
            raise ConfigError(f"bad job name {name!r}, use letters, digits, - _ .")
        if name in seen:
            raise ConfigError(f"job {name!r} is twice in config")
        seen.add(name)
        job = Job(
            name=item["name"],
            source=Path(source).expanduser(),
            exclude=list(exclude),
            keep=_check_keep(item.get("keep", keep), f"keep in job {item['name']}"),
        )
        jobs.append(job)
    if not jobs:
        raise ConfigError("no [[job]] in config")
    report_file = data.get("report_file")
    if report_file is not None and not isinstance(report_file, str):
        raise ConfigError("report_file must be a string")
    if report_file:
        report_file = Path(report_file).expanduser()
    return Config(dest=dest, jobs=jobs, keep=keep, report_file=report_file or None)


def _check_keep(value, where):
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ConfigError(f"{where} must be a number >= 1")
    return value
