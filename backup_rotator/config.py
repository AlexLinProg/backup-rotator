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


@dataclass
class Config:
    dest: Path
    jobs: list[Job]
    keep: int = 7


def load_config(path):
    path = Path(path)
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
    except FileNotFoundError:
        raise ConfigError(f"config not found: {path}")
    except tomllib.TOMLDecodeError as e:
        raise ConfigError(f"bad toml in {path}: {e}")

    if "dest" not in data:
        raise ConfigError("dest is missing")
    dest = Path(data["dest"]).expanduser()

    jobs = []
    for item in data.get("job", []):
        jobs.append(Job(
            name=item["name"],
            source=Path(item["source"]).expanduser(),
            exclude=list(item.get("exclude", [])),
        ))
    if not jobs:
        raise ConfigError("no [[job]] in config")
    keep = data.get("keep", 7)
    if not isinstance(keep, int) or keep < 1:
        raise ConfigError("keep must be a number >= 1")
    return Config(dest=dest, jobs=jobs, keep=keep)
