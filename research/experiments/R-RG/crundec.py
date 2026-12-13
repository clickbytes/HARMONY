"""Reproduce the external CRunDec comparator from one manually supplied wheel."""

import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

WHEEL = "138b233ec340f3982783cf5231eb5fd79f7bc5d34f365107f8b7c6c6d64995df"
MEMBERS = {
    "_rundec.pyd": "3919b1911d65c8caa404ca5e8e5f11631629ef7e0f615a7047aa019c0f5efb57",
    "rundec.py": "95c1b15b925891d2834f59325b617c6b23fc7e70f5dcf0f85fc8881e60f5961c",
}

# No wheel code runs in the parent. The worker has no user site or checkout import path.
WORKER = r"""
import sys,json
import scipy.optimize
sys.path.insert(0,sys.argv[1])
import rundec
rd=rundec.CRunDec()

def boundary(M,az,matched,c4,full=False):
    def pole(m,report=False):
        a5=rd.AlphasExact(az,91.1876,m,5,4)
        a6=rd.DecAsUpMS(a5,m,m,5,4) if matched else a5
        if full:
            predicted=rd.mMS2mOS(m,None,a6,m,6,4)
        else:
            predicted=m*(1+sum(c*a6**k for k,c in enumerate([0.4244,0.8345,2.375,c4],1)))
        if report:
            return dict(m=m,a5=a5,a6=a6,residual=predicted-M)
        return predicted-M
    return pole(scipy.optimize.brentq(pole,150,180,xtol=1e-12),True)

records=[]
for M in [170.,173.34,173.513,176.]:
    for az in [.1171,.1181,.1185,.1191]:
        records.append(dict(pole=M,az=az,
            three=boundary(M,az,False,0.),
            continuity=boundary(M,az,False,8.49),
            matched=boundary(M,az,True,8.49),
            updated=boundary(M,az,True,8.615),
            full=boundary(M,az,True,None,True)))
print(json.dumps(records,allow_nan=False))
"""


def main():
    if len(sys.argv) != 2 or not sys.flags.isolated or not sys.dont_write_bytecode:
        raise SystemExit("use python -I -B crundec.py PATH_TO_PINNED_WHEEL")
    with Path(sys.argv[1]).open("rb") as stream:
        if hashlib.sha256(stream.read(227368)).hexdigest() != WHEEL:
            raise SystemExit("wrong wheel")
        stream.seek(0)
        with tempfile.TemporaryDirectory() as folder, zipfile.ZipFile(stream) as z:
            for name, digest in MEMBERS.items():
                data = z.read(name)
                if hashlib.sha256(data).hexdigest() != digest:
                    raise SystemExit("unexpected content")
                with (Path(folder) / name).open("xb") as out:
                    out.write(data)
            p = subprocess.run(
                [sys.executable, "-I", "-B", "-c", WORKER, folder],
                cwd=folder,
                check=True,
                capture_output=True,
                timeout=60,
            )
            sys.stdout.buffer.write(p.stdout)


if __name__ == "__main__":
    main()
