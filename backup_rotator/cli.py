import argparse
import sys

from .archive import make_archive
from .config import ConfigError, load_config


def main(argv=None):
    parser = argparse.ArgumentParser(prog="backup_rotator")
    parser.add_argument("-c", "--config", default="config.toml")
    args = parser.parse_args(argv)

    try:
        cfg = load_config(args.config)
    except ConfigError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    for job in cfg.jobs:
        path = make_archive(job.source, cfg.dest / job.name, job.name, job.exclude)
        print(f"{job.name}: {path}")
    return 0
