"""Inventory all V0 matrices and stage a merge only when all 32 validate."""

import hashlib
import json
from pathlib import Path
import shutil
import sys

import map23r


ROOT = Path(__file__).resolve().parent


def main():
    baseline = {(row["atom"], row["q"]): row for row in json.loads((ROOT / "baseline_registry.json").read_bytes())}
    rows = []
    for atom in range(1, 5):
        for q in range(1, 9):
            case = ROOT / f"V0/a{atom}q{q}"
            matrix = case / f"work/HP/hp_v0.dns.pert_{atom}.q_{q}.dat"
            row = {"atom": atom, "q": q, "file": matrix.relative_to(ROOT).as_posix(),
                   "origin": "baseline" if (atom, q) in baseline else "new", "status": "invalid"}
            try:
                digest = hashlib.sha256(matrix.read_bytes()).hexdigest()
                assert digest == (case / "response.sha256").read_text().strip(), "Response receipt differs."
                map23r.validate_dns(matrix, atom, q)
                if (atom, q) in baseline:
                    assert digest == baseline[atom, q]["sha256"], "Baseline digest differs."
                    row["source"] = baseline[atom, q]
                else:
                    record = json.loads((case / "verification.json").read_bytes())
                    assert record["status"] == "RESPONSE_VERIFIED"
                    assert record["atom"] == atom and record["q"] == q
                    assert record["launcher_exit"] == 0 and record["CG100_verified"]
                    assert record["NSCF_bands_completed"] and not record["NSCF_eigenvalue_warnings"]
                    row["verification_sha256"] = hashlib.sha256((case / "verification.json").read_bytes()).hexdigest()
                row.update(status="verified", sha256=digest)
            except (OSError, ValueError, AssertionError, IndexError, KeyError) as error:
                row["error"] = str(error)
            rows.append(row)
    count = sum(row["status"] == "verified" for row in rows)
    inventory = {"verified_responses": count, "required_responses": 32, "rows": rows}
    (ROOT / "response_inventory.json").write_text(json.dumps(inventory, indent=2) + "\n")
    print(f"Validated V0 responses: {count}/32")
    if count != 32:
        for row in rows:
            if row["status"] != "verified":
                print(f"Missing or invalid: atom {row['atom']}, q {row['q']}: {row['error']}")
        return 2
    destination = ROOT / "V0/merge/work/HP"
    destination.mkdir(parents=True, exist_ok=True)
    for row in rows:
        target = destination / Path(row["file"]).name
        if target.exists():
            assert hashlib.sha256(target.read_bytes()).hexdigest() == row["sha256"]
        else:
            shutil.copyfile(ROOT / row["file"], target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
