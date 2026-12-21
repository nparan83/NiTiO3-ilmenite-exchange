"""Classify one V0 HP run and seal its converged, warning-free response."""

import json
from pathlib import Path
import re
import shutil
import sys

import map23r


ROOT = Path(__file__).resolve().parent


def main():
    atom, q = map(int, sys.argv[1:])
    case = ROOT / f"V0/a{atom}q{q}"
    log = (case / "hp.out").read_text(errors="replace")
    rc = int((case / "hp_exit.txt").read_text())
    bands = "End of band structure calculation" in log
    cg100 = bool(re.search(r"HP NSCF CG iteration limit\s*=\s*100\b", log)) and "CG style diagonalization" in log
    warnings = re.findall(r"c_bands:\s*\d+ eigenvalues not converged", log)
    time_limit = "Maximum CPU time exceeded" in log
    converged = log.count("CONVERGENCE HAS BEEN REACHED") == 1 and "JOB DONE." in log
    validation_error = None
    private_save_bytes = 0
    if not bands:
        status = "NSCF_TIME_LIMIT" if time_limit else "NSCF_FAILED"
    elif not cg100:
        status = "CG100_UNVERIFIED"
    elif warnings:
        status = "NSCF_EIGENVALUE_WARNINGS"
    elif rc != 0 or not converged:
        status = "RESPONSE_TIME_LIMIT" if time_limit else "RESPONSE_INCOMPLETE"
    else:
        try:
            scratch = case / "work/HP"
            assert not scratch.is_symlink() and scratch.resolve().parent == (case / "work").resolve()
            schema = scratch / "hp_v0.save/data-file-schema.xml"
            if schema.is_file():
                shutil.copyfile(schema, case / "nscf_schema.xml")
            private_save = scratch / "hp_v0.save"
            if private_save.is_dir() and not private_save.is_symlink():
                private_save_bytes = sum(p.stat().st_size for p in private_save.rglob("*") if p.is_file() and not p.is_symlink() and p.stat().st_nlink == 1)
            map23r.seal("V0", atom, q)
            status = "RESPONSE_VERIFIED"
        except (AssertionError, ValueError, IndexError, OSError) as error:
            status = "RESPONSE_VALIDATION_FAILED"
            validation_error = str(error)
    record = {"atom": atom, "q": q, "status": status, "launcher_exit": rc, "CG100_verified": cg100,
              "NSCF_bands_completed": bands, "NSCF_eigenvalue_warnings": warnings,
              "time_limit_reported": time_limit, "response_converged": converged}
    if validation_error is not None:
        record["validation_error"] = validation_error
    if status == "RESPONSE_VERIFIED":
        scratch = case / "work/HP"
        assert scratch.resolve().parent == (case / "work").resolve()
        removed, size = 0, 0
        for path in scratch.iterdir():
            if re.fullmatch(r"hp_v0\.wfc\d+", path.name) and path.is_file() and not path.is_symlink():
                size += path.stat().st_size
                path.unlink()
                removed += 1
        record["private_save_regular_bytes_removed"] = private_save_bytes
        record["cleanup_files"] = removed
        record["cleanup_bytes"] = size
    (case / "diagnostic_status.txt").write_text(status + "\n")
    (case / "verification.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))
    return 0 if status == "RESPONSE_VERIFIED" else 1


if __name__ == "__main__":
    sys.exit(main())
