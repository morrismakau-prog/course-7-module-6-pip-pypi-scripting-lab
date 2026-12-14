"""Entry point:  python task_cli.py <command> ...  (see --help)."""
import sys

from lib.cli import main

if __name__ == "__main__":
    sys.exit(main())
