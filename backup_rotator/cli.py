import argparse
import sys

from .archive import make_archive
from .config import ConfigError, load_config
from .rotate import list_archives, rotate
from .verify import verify_archive


def cmd_run(cfg, args):
    failed = 0
    for job in cfg.jobs:
        path = make_archive(job.source, cfg.dest / job.name, job.name, job.exclude)
        problem = verify_archive(path)
        if problem:
            # new copy is broken, so old ones stay untouched
            failed += 1
            print(f"{job.name}: new archive is bad ({problem}), old copies kept")
            continue
        removed = rotate(cfg.dest / job.name, job.name, job.keep)
        print(f"{job.name}: {path}, removed {len(removed)} old")
    return 1 if failed else 0


def cmd_verify(cfg, args):
    bad = 0
    for job in cfg.jobs:
        for path in list_archives(cfg.dest / job.name, job.name):
            problem = verify_archive(path)
            if problem:
                bad += 1
                print(f"BAD  {path.name}: {problem}")
            else:
                print(f"ok   {path.name}")
    return 1 if bad else 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="backup_rotator")
    parser.add_argument("-c", "--config", default="config.toml")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("run", help="make new archives and remove old ones")
    sub.add_parser("verify", help="check all archives")
    args = parser.parse_args(argv)

    try:
        cfg = load_config(args.config)
    except ConfigError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    commands = {"run": cmd_run, "verify": cmd_verify}
    return commands[args.command](cfg, args)
