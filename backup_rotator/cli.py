import argparse
import sys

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
        print(f"{job.name}: {job.source} -> {cfg.dest}")
    return 0
