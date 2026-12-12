"""Small offline replay interface. Input for restore is UTF-8 bytes from stdin."""

import argparse
import json
import sys

from . import LIMIT, packet, replay, restore


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("packet", "restore", "replay"))
    action = parser.parse_args().action
    try:
        if action == "packet":
            print(packet().decode("ascii"))
        else:
            report = restore(sys.stdin.buffer.read(LIMIT + 1)) if action == "restore" else replay(packet())
            print(json.dumps(report, indent=2, sort_keys=True))
    except (ValueError, OSError) as exc:
        print(f"Refused: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
