# backup-rotator

Small script that backs up folders into tar.gz and keeps only the last N copies. I made it because
copying folders by hand before every big change got boring, and old copies just filled the disk.

## What it does
- packs each folder from the config into `name-YYYYmmdd-HHMMSS.tar.gz`
- skips files by pattern (`node_modules`, `*.tmp` and so on)
- keeps the last N archives for each folder, older ones are removed
- saves sha256 next to every archive and checks it
- writes a short report: what was packed, size, how many files, what was removed

No dependencies, only Python 3.11+ standard library.

## How to run
1. copy `config.example.toml` to `config.toml` and put your folders there
2. `python3 -m backup_rotator -c config.toml run --dry-run` to see what will happen
3. `python3 -m backup_rotator -c config.toml run`

Report looks like this:

```
backup report 2026-12-04 03:30
notes     ok    notes-20261204-033001.tar.gz, 1.2 MB, 134 files, 0.4s, removed 1 old
projects  FAIL  source folder not found: /home/user/projects
total: 1 ok, 1 failed
```

Exit code is 0 if all jobs are fine, 1 if something failed, 2 if the config is wrong. So it's easy to hook
into cron or systemd and get an alert.

## Commands
- `run` - make new archives, check them, remove old ones
- `run --dry-run` - only show what would be packed and removed
- `verify` - check sha256 and read every archive to the end
- `list` - show archives of each job

Any command takes `--job name` (can repeat) if you need only some jobs.

## Config

```toml
dest = "~/backups"                          # archives go to dest/<job name>/
keep = 7                                    # default for all jobs
report_file = "~/backups/last-report.txt"   # optional

[[job]]
name = "notes"
source = "~/notes"
keep = 30                                   # this job keeps more

[[job]]
name = "projects"
source = "~/projects"
exclude = ["node_modules", ".venv", "*.tmp"]
```

Pattern in `exclude` matches file name or any folder in the path, so `node_modules` skips it on every level.

Some details, if you care:
- archive is written to `.part` first and renamed only when done, so a crash never leaves a half archive
- new archive is checked before old ones are removed. If it's broken, old copies stay
- `.sha256` files are in `sha256sum` format, so `sha256sum -c` works without this script

## Run on schedule
In `contrib/` there are templates for systemd: a service and a timer (every night at 03:30).
Change user and paths, then copy them to `/etc/systemd/system/` and run
`systemctl enable --now backup-rotator.timer`. Logs are in `journalctl -u backup-rotator`.

## Tests
`python3 -m unittest`

## What next
Maybe zstd instead of gzip and keeping copies by day/week/month, not only last N)
