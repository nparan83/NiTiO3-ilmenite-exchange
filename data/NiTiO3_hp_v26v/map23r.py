"""Prepare, check, and gather the individual V23 Hubbard response calculations."""

from hashlib import sha256
from pathlib import Path
import re
import shutil
import sys


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "NiTiO3_hp_v23"
XML_SHA = {
    "V0": "960035e48eb86fa46737f4767ca88d77066c5fd56deb38cb80b6c69106e4cb31",
    "V4": "9fd1f49c85e6b4e190d4ad71f6179d99fa113ad1cbdc8982e4a6da7b265073dd",
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_exact(path, data):
    if path.exists():
        assert path.read_bytes() == data, path
    else:
        path.write_bytes(data)


def response_file(directory, geometry, atom, q):
    return directory / "work" / "HP" / f"hp_{geometry.lower()}.dns.pert_{atom}.q_{q}.dat"


def validate_dns(path, atom, q):
    lines = path.read_text(encoding="ascii").splitlines()
    assert re.search(rf"Perturbed atom #\s*{atom}\s*,", lines[0]), path
    assert re.search(rf"q #\s*{q}\s*=", lines[1]), path
    matrices = [line.split()[-2] for line in lines if "Response occupation matrix" in line]
    assert matrices == ["dns0", "dnsscf"], path
    site_rows = [tuple(map(int, re.findall(r"\d+", line))) for line in lines if "Hubbard atom" in line]
    assert site_rows == [(a, s) for _ in range(2) for a in range(1, 5) for s in (1, 2)], path
    number = r"[+-]?\d+\.\d+"
    elements = [tuple(map(int, line.split()[:2])) for line in lines
                if re.fullmatch(rf"\s*\d+\s+\d+\s+{number}\s+{number}\s*", line)]
    assert elements == [(i, j) for _ in range(16) for i in range(1, 6) for j in range(1, 6)], path


def write_input(path, base, extra):
    assert base.endswith("/\n")
    write_exact(path, (base[:-2] + extra + "/\n").encode("ascii"))


def reusable(seed, atom, q):
    if (atom, q) != (1, 1) or not seed.is_file():
        return False
    try:
        validate_dns(seed, atom, q)
    except (AssertionError, ValueError, IndexError, OSError) as error:
        print(f"Recalculate {seed}: {error}", file=sys.stderr)
        return False
    return True


def prepare():
    tasks, seeds = [], []
    pseudo = ROOT / "NiTiO3_pbe20_ni10_v5"
    if not pseudo.is_symlink():
        pseudo.symlink_to(ROOT.parent / pseudo.name, target_is_directory=True)
    assert pseudo.resolve(strict=True) == (ROOT.parent / pseudo.name).resolve(strict=True)
    for geo, expected in XML_SHA.items():
        old = SOURCE / geo
        prefix = f"hp_{geo.lower()}"
        save = old / "work" / f"{prefix}.save"
        assert digest(save / "data-file-schema.xml") == digest(old / "fixed.xml") == expected
        for spin in ("up", "dw"):
            for k in range(1, 37):
                assert any(p.stat().st_size for p in save.glob(f"wfc{spin}{k}.*")), (save, spin, k)
        base = (old / "hp.in").read_text(encoding="ascii")
        assert base.count("max_seconds = 17600") == 1
        base = base.replace("max_seconds = 17600", "max_seconds = 28200")
        geometry = ROOT / geo
        merge = geometry / "merge"
        for directory in (merge, *(geometry / f"a{atom}q{q}" for atom in range(1, 5) for q in range(1, 9))):
            work = directory / "work"
            work.mkdir(parents=True, exist_ok=True)
            link = work / save.name
            if not link.is_symlink():
                link.symlink_to(save, target_is_directory=True)
            assert link.resolve(strict=True) == save.resolve(strict=True)
        for atom in range(1, 5):
            perturbation = f" perturb_only_atom({atom}) = .true.,\n"
            write_input(merge / f"sum_a{atom}.in", base, perturbation + " sum_pertq = .true.,\n")
            for q in range(1, 9):
                directory = geometry / f"a{atom}q{q}"
                seed = response_file(old, geo, atom, q)
                if reusable(seed, atom, q):
                    output = response_file(directory, geo, atom, q)
                    output.parent.mkdir(exist_ok=True)
                    write_exact(output, seed.read_bytes())
                    write_exact(directory / "response.sha256", (digest(output) + "\n").encode("ascii"))
                    seeds.append(f"{geo}\t{atom}\t{q}\t{digest(output)}\t{seed.relative_to(ROOT.parent)}\n")
                else:
                    write_input(directory / "hp.in", base, perturbation + f" start_q = {q}, last_q = {q},\n")
                    tasks.append(f"{geo}\t{atom}\t{q}\n")
        write_input(merge / "compute.in", base, " compute_hp = .true.,\n")
    write_exact(ROOT / "tasks.tsv", "".join(tasks).encode("ascii"))
    write_exact(ROOT / "reused.tsv", "".join(seeds).encode("ascii"))
    print(f"{len(seeds)} existing responses, {len(tasks)} new tasks")


def seal(geo, atom, q):
    directory = ROOT / geo / f"a{atom}q{q}"
    log = (directory / "hp.out").read_text(encoding="ascii", errors="replace")
    assert "JOB DONE." in log and log.count("CONVERGENCE HAS BEEN REACHED") == 1
    assert re.findall(r"PERTURBED ATOM #\s*(\d+)", log) == [str(atom)]
    assert re.findall(r"Calculation for q #\s*(\d+)", log) == [str(q)]
    path = response_file(directory, geo, atom, q)
    validate_dns(path, atom, q)
    write_exact(directory / "response.sha256", (digest(path) + "\n").encode("ascii"))
    # HP may write a separate NSCF save inside this task's private HP directory.
    scratch = path.parent / f"hp_{geo.lower()}.save"
    if scratch.exists():
        assert not scratch.is_symlink() and scratch.resolve().parent == path.parent.resolve()
        shutil.rmtree(scratch)


def gather(geo):
    merge = ROOT / geo / "merge"
    (merge / "work" / "HP").mkdir(exist_ok=True)
    for atom in range(1, 5):
        for q in range(1, 9):
            directory = ROOT / geo / f"a{atom}q{q}"
            source = response_file(directory, geo, atom, q)
            assert digest(source) == (directory / "response.sha256").read_text(encoding="ascii").strip(), source
            validate_dns(source, atom, q)
            write_exact(response_file(merge, geo, atom, q), source.read_bytes())


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "prepare":
        prepare()
    elif mode == "seal":
        geo, atom, q = args
        seal(geo, int(atom), int(q))
    elif mode == "gather":
        gather(*args)
    else:
        raise ValueError(mode)
