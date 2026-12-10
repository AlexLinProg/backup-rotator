import argparse
import sys
import time
from datetime import datetime

from .archive import make_archive
from .config import ConfigError, load_config
from .report import JobResult, format_report
from .rotate import list_archives, rotate
from .verify import verify_archive


def run_job(cfg, job):
    result = JobResult(name=job.name)
    t0 = time.monotonic()
    if not job.source.is_dir():
        result.error = f"source folder not found: {job.source}"
        return result
    try:
        path, files = make_archive(job.source, cfg.dest / job.name, job.name, job.exclude)
    except OSError as e:
        # one broken job should not stop the others
        result.error = f"archive failed: {e}"
        return result
    result.archive, result.files = path, files
    result.size = path.stat().st_size
    problem = verify_archive(path)
    if problem:
        # new copy is broken, so old ones stay untouched
        result.error = f"new archive is bad ({problem}), old copies kept"
    else:
        result.removed = rotate(cfg.dest / job.name, job.name, job.keep)
        result.ok = True
    result.seconds = time.monotonic() - t0
    return result


def pick_jobs(cfg, names):
    if not names:
        return cfg.jobs
    known = {job.name: job for job in cfg.jobs}
    unknown = [n for n in names if n not in known]
    if unknown:
        raise ConfigError(f"unknown job: {', '.join(unknown)}")
    return [known[n] for n in names]


def cmd_run(cfg, args):
    started = datetime.now()
    results = [run_job(cfg, job) for job in pick_jobs(cfg, args.job)]
    text = format_report(results, started)
    print(text, end="")
    if cfg.report_file:
        # last report only, history is in the journal if you run it with systemd
        cfg.report_file.parent.mkdir(parents=True, exist_ok=True)
        cfg.report_file.write_text(text)
    return 0 if all(r.ok for r in results) else 1


def cmd_verify(cfg, args):
    bad = 0
    for job in pick_jobs(cfg, args.job):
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
    for name, text in (
        ("run", "make new archives and remove old ones"),
        ("verify", "check all archives"),
    ):
        p = sub.add_parser(name, help=text)
        p.add_argument("-j", "--job", action="append", help="only this job (can repeat)")
    args = parser.parse_args(argv)

    commands = {"run": cmd_run, "verify": cmd_verify}
    try:
        cfg = load_config(args.config)
        return commands[args.command](cfg, args)
    except ConfigError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
