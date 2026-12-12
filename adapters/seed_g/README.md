# SEED-G graph interchange

HARMONY local adapter, harmony.seed-g/1. [Replay the controls](../../research/evidence/G02.06/premises.html) · [Semantic mapping and loss report](../../research/interop/seed-g.md) · [Independent checks](../../tests/seed_g/README.md)

From the repository root, use Python 3.12 or later. This example writes a temporary packet using the Python API, then reads it through the public commands. The PowerShell example uses an exclusive new path and keeps JSON bytes in UTF-8.

```powershell
$packet = Join-Path $env:TEMP ("diffusion-" + [guid]::NewGuid() + ".json")
python -B -c "import sys,adapters.seed_g as g; open(sys.argv[1],'xb').write(g.serialize(g.import_graph(g.read(sys.argv[2]))))" $packet adapters/seed_g/upstream/data/graphs/diffusion.json
python -B -m adapters.seed_g export $packet
python -B -m adapters.seed_g derive $packet adapters/seed_g/examples/derive.json
python -B -m adapters.seed_g bind $packet adapters/seed_g/examples/diffusion.json
python -B -m adapters.seed_g import adapters/seed_g/upstream/data/graphs/oscillators.json
```

All four CLI commands emit JSON on stdout and return 0 on success. Refusals emit a reason on stderr and return 2. Use import to produce a normalized packet. Export reconstructs and validates the source and recomputes the entire packet, including the loss report. Derive tests one conditional relation. Bind builds a data-only record of the values and local rules needed for the two reference implementations. The [spring request](examples/spring.json) needs an oscillators packet.

## Trust boundary

The shipped schema, validator, package initializer and two fixture files under [upstream](upstream/) are unchanged LF copies from [clickbytes/SEED-G at c0584e7f0e12](https://github.com/clickbytes/SEED-G/tree/c0584e7f0e127f667127c2bdbb1712d8582d86e6). The original [CC0 1.0 text](upstream/LICENSE) and [REUSE metadata](upstream/REUSE.toml) accompany them. These terms apply to the selected upstream files. [Full hashes](../../research/protocols/seed-g.md) are recorded separately. No dependency on an adjacent checkout or a network service. The trusted static implementation imports the pinned native validator and checks its schema digest. As with other local tools, use a trusted installation.

Accept ordinary UTF-8 files of at most 512 KiB. Canonical JSON must fit below that size, with at most 24 nesting levels below the root, 2048 entries per collection and 256 characters per identifier. Only strings, objects, arrays and bounded integer tokens are used. The profile rejects duplicate keys, floats, booleans, null, lone surrogates and unrecognized structures. Request inputs use integer scales. Both the derived packet and the exported form must fit. Local identifier validation uses the full written grammar, including the final character.

HARMONY recognizes the two selected graphs by SHA-256 over sorted, compact, ASCII-escaped JSON. This identifies matching content even if the source was reprinted. It cannot authenticate who supplied it. Other well-formed content can be mapped and exported but has no authority to derive or bind results. Changes to statements, order of premise arrays, evidence, units or context require separate review. No expressions are interpreted. No embedded command, URL, mapping or arbitrary module is executed. No automatic registration, pin change, graph search or proof engine.
