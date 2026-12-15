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
