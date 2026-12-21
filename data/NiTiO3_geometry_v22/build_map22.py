"""Generate matched A-type and cfg_03 SCFs on the V11 relaxed V0 geometry."""

from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET


def main():
    template = Path("NiTiO3_kmesh4_v13/AFM/scf.in").read_text(encoding="ascii")
    head = template.split("CELL_PARAMETERS angstrom\n")[0]
    head = head.replace("startingpot = 'file'", "startingpot = 'atomic'")
    head = head.replace("max_seconds = 2580", "max_seconds = 6900")
    tail = template.split("K_POINTS automatic\n")[1]
    source = Path("NiTiO3_ionrelax_v11/V0/work/nti_kmesh20_v9_afm.save/data-file-schema.xml")
    xml = ET.fromstring(source.read_bytes())
    assert xml.findtext("exit_status") == "0"
    assert xml.findtext("output/convergence_info/opt_conv/convergence_achieved") == "true"
    structure = xml.find("output/atomic_structure")
    lattice = [" ".join(row.text.split()) for row in structure.find("cell")]
    atoms = [[row.attrib["name"], *row.text.split()] for row in structure.find("atomic_positions")]
    assert len(lattice) == 3 and len(atoms) == 20
    assert [i for i, row in enumerate(atoms) if row[0].startswith("Ni")] == [0, 1, 7, 8]
    assert [atoms[i][0] for i in [0, 1, 7, 8]] == ["Ni1", "Ni2", "Ni2", "Ni1"]

    root = Path("NiTiO3_geometry_v22")
    table = ["case\tconfiguration\tvariant"]
    for line in Path("map22_cases.tsv").read_text(encoding="ascii").splitlines():
        name, state, u, expected = line.split()
        assert state in ("cfg_02", "cfg_03")
        positions = [row.copy() for row in atoms]
        if state == "cfg_03":
            positions[7][0], positions[8][0] = "Ni1", "Ni2"
        terms = tail.replace("U Ni1-3d 5.0", f"U Ni1-3d {u}").replace("U Ni2-3d 5.0", f"U Ni2-3d {u}")
        deck = head.replace("prefix = 'nti_vol04_afm'", f"prefix = '{name}'")
        deck += "CELL_PARAMETERS bohr\n" + "\n".join(lattice) + "\nATOMIC_POSITIONS bohr\n"
        deck += "\n".join(" ".join(row) for row in positions) + "\nK_POINTS automatic\n" + terms
        raw = deck.encode("ascii")
        assert sha256(raw).hexdigest() == expected, name
        directory = root / name
        directory.mkdir(parents=True, exist_ok=True)
        assert not (directory / "scf.out").exists(), name
        (directory / "scf.in").write_bytes(raw)
        table.append(f"{name}\t{state}\t{u}")
    (root / "cases.tsv").write_bytes(("\n".join(table) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
