import argparse


def main(argv=None):
    parser = argparse.ArgumentParser(prog="backup_rotator")
    parser.add_argument("-c", "--config", default="config.toml")
    args = parser.parse_args(argv)
    print(f"config: {args.config}")
    return 0
