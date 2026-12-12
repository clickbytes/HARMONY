# MATTER context adapter

[Try the observation and source controls](../../research/evidence/G02.07/context.html) · [Scope and losses](../../research/interop/matter.md) · [Checks](../../tests/matter/README.md)

From the repository root, use Python 3.12 or later. No third-party Python packages are required for the adapter.

```powershell
python -B -m adapters.matter packet
python -B -m adapters.matter packet | python -B -m adapters.matter restore
python -B -m adapters.matter replay
```

The first command produces a compact ASCII JSON document. The second reconstructs selected original records from a verified document on standard input. The third compares sources and runs the pinned quantity reference on the built-in records. Exit code 0 indicates successful operation. A rejected packet exits 2 with a diagnostic on stderr. A valid replay may include scientific refusals such as incompatible dimensions.

## Python API

```python
from adapters import matter

data = matter.packet()
native = matter.restore(data)
run = matter.replay(data)
assert run["classifications"]["prefix 2: q"] == "UNKNOWN:-1,0,1"
assert run["classifications"]["prefix 3: q"] == "EXACT:0"
assert run["common_sources"]["shared_C_D"] == ["Y"]
assert native["Q-0006"]["add absolute + difference"]["a"]["d"] == "TABS"
```

- `packet()` imports the fixed selection from the local read-only fixtures and returns canonical JSON bytes. It records source identifiers and all eight LF digests. The profile is `harmony.matter/1`.
- `restore(data)` verifies the entire packet against the local selection, then reverses the mappings. Only JSON bytes up to 65,536 bytes are accepted. Whitespace, key order and equivalent string escaping are immaterial. Unknown fields, floats, duplicate keys, mixed origins and changes to any semantic value fail. There is no expression interpreter or file path in the input interface.
- `replay(data)` returns a new result including the host work, conversions and common ancestors for all ordered T50 pairs.
- `ancestry(nodes)` is a separate structural helper for a complete DAG of 1–32 synthetic identities. It handles up to three named parent slots. Cycles or missing parents raise ValueError. Running it on a new graph never grants a source identity or turns it into a reviewed record.
- `temperature_role(operand, port)` checks the semantic kind of a Q-0006 operand against the thermal expression. It always returns unbound on a compatible kind because U has no stated scale. This helper cannot certify the origin of a supplied operand.

The trusted code, supporting data and original licence under [upstream](upstream/) are unchanged files from [MATTER 4c7fbd0b5ddc](https://github.com/clickbytes/MATTER/tree/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7). See [CC0 1.0](upstream/LICENSE), [REUSE metadata](upstream/REUSE.toml) and the [pinned digest inventory](../../research/protocols/matter.md). Only the reviewed host reference function is called. Running its upstream script as a program would regenerate a manifest and is outside this interface. The local installation is trusted, including Python's module search path. The file checks detect data drift. They do not authenticate the installation or protect against an attacker who can edit the code or its pins.
