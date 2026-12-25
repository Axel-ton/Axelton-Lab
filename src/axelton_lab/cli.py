"""Command-line entrypoint for Axelton Lab."""

import argparse

from . import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="axelton-lab",
        description="Human-AI workflow and creative metadata foundation.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("status", help="Show the installed package version.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "status":
        print(f"Axelton Lab {__version__} — scaffold initialized.")
    else:
        build_parser().print_help()


if __name__ == "__main__":
    main()
