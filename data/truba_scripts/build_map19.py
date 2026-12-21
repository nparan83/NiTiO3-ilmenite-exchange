"""Generate the fourteen remaining 40-atom inputs from the verified AFM deck."""

from hashlib import sha256
from pathlib import Path


SOURCE = Path("NiTiO3_mapping_v15/mesh_cfg_02/scf.in")
RUN = Path("NiTiO3_mapping_v19")


def main():
    original = SOURCE.read_text(encoding="ascii")
    head, positions = original.split("ATOMIC_POSITIONS crystal\n")
    atoms, tail = positions.split("K_POINTS automatic\n")
    atom_lines = atoms.splitlines()
    ni_sites = [i for i, line in enumerate(atom_lines) if line.split()[0] in ("Ni1", "Ni2")]
    assert len(atom_lines) == 40 and len(ni_sites) == 8
    assert "".join("+" if atom_lines[i].split()[0] == "Ni1" else "-" for i in ni_sites) == "+--+-++-"
    assert "startingpot = 'atomic'" in head and "startingwfc = 'atomic+random'" in head
    head = head.replace("max_seconds = 8400", "max_seconds = 28200")
    cases = ["case\tconfiguration\tvariant"]
    lines = Path("map19_cases.tsv").read_text(encoding="ascii").splitlines()
    assert len(lines) == 14
    for line in lines:
        name, role, spins, expected = line.split()
        assert role in ("fit", "held_out") and len(spins) == len(ni_sites)
        assert set(spins) == {"+", "-"}
        body = atom_lines.copy()
        for i, spin in zip(ni_sites, spins):
            body[i] = ("Ni1" if spin == "+" else "Ni2") + body[i][3:]
        deck = head.replace("prefix = 'mesh_cfg_02'", f"prefix = '{name}'")
        deck += "ATOMIC_POSITIONS crystal\n" + "\n".join(body) + "\nK_POINTS automatic\n" + tail
        raw = deck.encode("ascii")
        assert sha256(raw).hexdigest() == expected, name
        directory = RUN / name
        directory.mkdir(parents=True, exist_ok=True)
        assert not (directory / "scf.out").exists(), name
        (directory / "scf.in").write_bytes(raw)
        cases.append(f"{name}\t{name}\t{role}")
    (RUN / "cases.tsv").write_bytes(("\n".join(cases) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
