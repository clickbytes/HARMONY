"""Use with python -B -m adapters.seed_g from the repository root."""

import sys
from . import bind, derive, export_graph, import_graph, read, serialize


def main(args):
    match args:
        case ["import", source]:
            return import_graph(read(source))
        case ["export", packet]:
            return export_graph(read(packet))
        case ["derive", packet, question]:
            return derive(read(packet), read(question))
        case ["bind", packet, question]:
            return bind(read(packet), read(question))
        case _:
            raise ValueError(
                "expected import SOURCE | export PACKET | derive PACKET QUESTION | bind PACKET REQUEST"
            )


if __name__ == "__main__":
    try:
        sys.stdout.buffer.write(serialize(main(sys.argv[1:])))
    except (OSError, ValueError, RecursionError) as error:
        print("Interchange refused", ascii(str(error))[:200], file=sys.stderr)
        raise SystemExit(2) from None
