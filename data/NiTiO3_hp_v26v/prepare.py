"""Prepare the nine private response tasks and the V0 merge directory."""

import hashlib
import json
from pathlib import Path

import map23r


ROOT = Path(__file__).resolve().parent


def link_directory(path, target):
    if not path.is_symlink():
        path.symlink_to(target, target_is_directory=True)
    assert path.resolve(strict=True) == target.resolve(strict=True), path


def main():
    plan = json.loads((ROOT / "source.json").read_bytes())
    seed = Path(plan["seed_directory"])
    assert hashlib.sha256((seed / "data-file-schema.xml").read_bytes()).hexdigest() == plan["seed_xml_sha256"]
    for spin in ("up", "dw"):
        for k in range(1, 37):
            assert any(path.is_file() and path.stat().st_size for path in seed.glob(f"wfc{spin}{k}.*")), (spin, k)
    (ROOT / "logs").mkdir(exist_ok=True)
    link_directory(ROOT / "compiler64", Path(plan["compiler64_directory"]))
    link_directory(ROOT / "NiTiO3_pbe20_ni10_v5", ROOT.parent / "NiTiO3_pbe20_ni10_v5")
    baseline = json.loads((ROOT / "baseline_registry.json").read_bytes())
    assert len(baseline) == plan["baseline_responses"] == 23
    for row in baseline:
        path = ROOT / row["file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
        map23r.validate_dns(path, row["atom"], row["q"])
    for atom, q in plan["missing"]:
        case = ROOT / f"V0/a{atom}q{q}"
        assert (case / "hp.in").is_file()
        assert not (case / "hp.out").exists() and not (case / "work/HP").exists()
        (case / "work").mkdir(exist_ok=True)
        link_directory(case / "work/hp_v0.save", seed)
    merge = ROOT / "V0/merge/work"
    merge.mkdir(exist_ok=True)
    link_directory(merge / "hp_v0.save", seed)
    print("Prepared nine response tasks, 23 validated baseline matrices and the V0 merge.")


if __name__ == "__main__":
    main()
