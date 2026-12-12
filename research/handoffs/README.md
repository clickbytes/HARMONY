# Review two questions offline

[Scientific example and exchange rules](../../docs/EXCHANGE.md) · [Request sources](example/HARMONY/) · [Protocol](../protocols/handoffs.md) · [Control results](../evidence/G04.02/audit.json)

From the repository root with Python and jsonschema installed, run the following PowerShell commands. The tool writes its result to standard output only. The example packages are already present, so replaying the commands needs no new files.

```powershell
$id = 'example:HARMONY/GAP-0100'
python -B tools/packet.py route $id
python -B tools/packet.py export $id | python -B tools/packet.py verify $id
Get-Content -LiteralPath research/handoffs/packages/0100-reply.json | python -B tools/packet.py import $id
python -B -m unittest discover -s research/handoffs -v
python -B research/handoffs/audit.py
```

A successful command exits 0. A declined operation exits 2 with a diagnostic on stderr. A successful routing inspection can return denied, unmatched or duplicate. Check its status before preparing a review package. A successful import means a receipt was issued. It confers no scientific disposition. Keep all records local.

| Example ID under example:HARMONY | Request | Synthetic reply | Receipt |
| --- | --- | --- | --- |
| GAP-0100 | [Pooled inputs](packages/0100-request.json) | [Endpoint bound](packages/0100-reply.json) | [Pending replay](packages/0100-receipt.json) |
| GAP-0101 | [Extra observation](packages/0101-request.json) | [Conditional bound](packages/0101-reply.json) | [Pending replay](packages/0101-receipt.json) |
| GAP-0102 | Matching capability, preparation denied | None | None |
| GAP-0103 | Sensor calibration has no matching capability | None | None |
| GAP-0104 | Duplicate of GAP-0100 | None | None |

To inspect an example as ordinary indented JSON, pipe an export to `python -B -m json.tool`. Preserve the original wire bytes separately. The verifier rejects reformatted input. Neither the [older tutorial](../../docs/GAP_EXAMPLE.md) nor the [two live gaps](../gaps/README.md) is eligible for this demonstration.
