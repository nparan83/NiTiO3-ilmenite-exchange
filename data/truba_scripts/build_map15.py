from hashlib import sha256
from pathlib import Path

run = Path("NiTiO3_mapping_v15")
source = Path("NiTiO3_kmesh4_v13/AFM/scf.in").read_bytes()
assert sha256(source).hexdigest() == "a68200729786672fe99250cccc448953b10a116d41dc98bbf93d4143f6d7114a"
head, rest = source.decode("ascii").split("CELL_PARAMETERS angstrom\n")
cell, atoms = rest.split("ATOMIC_POSITIONS crystal\n")
cell = cell.splitlines()
cell[1] = " ".join(f"{2 * float(x):.14f}" for x in cell[1].split())
atoms = [line.split() for line in atoms.splitlines()[:20]]
order = (0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,
         27,28,29,30,32,34,36,20,21,22,23,37,24,38,25,39,26,31,33,35)
spins = {"cfg_01": "++++++++", "cfg_02": "+--+-++-",
         "cfg_05": "+--++--+", "cfg_09": "+++++++-"}
variants = {"base": ("4 2 4", 90, 1200), "mesh": ("5 3 5", 90, 1200),
            "cutoff": ("4 2 4", 110, 1600)}
replacements = [("nat = 20", "nat = 40"), ("nbnd = 104", "nbnd = 208"),
                ("max_seconds = 2580", "max_seconds = 8400"),
                ("startingpot = 'file'", "startingpot = 'atomic'")]
for old, new in replacements:
    assert head.count(old) == 1, old
    head = head.replace(old, new)

def write_exact(path, data):
    if path.exists():
        assert path.read_bytes() == data, f"Existing file differs: {path}"
    else:
        path.write_bytes(data)

run.mkdir(exist_ok=True)
write_exact(run / "v4_source.in", source)
cases = ["case\tconfiguration\tvariant"]
for variant, (mesh, wfc, rho) in variants.items():
    for cfg, pattern in spins.items():
        case = f"{variant}_{cfg}"
        case_dir = run / case
        case_dir.mkdir(exist_ok=True)
        deck = head.replace("nti_vol04_afm", case)
        deck = deck.replace("ecutwfc = 90.0", f"ecutwfc = {wfc}.0")
        deck = deck.replace("ecutrho = 1200.0", f"ecutrho = {rho}.0")
        if cfg == "cfg_01":
            deck = deck.replace("-0.27000000", "0.27000000")
        labels = iter(pattern)
        positions = []
        for slot in order:
            label, x, y, z = atoms[slot % 20]
            if label.startswith("Ni") and cfg != "cfg_01":
                label = "Ni1" if next(labels) == "+" else "Ni2"
            positions.append(f"{label} {float(x):.10f} {(float(y)+slot//20)/2:.11f} {float(z):.10f}")
        deck += "CELL_PARAMETERS angstrom\n" + "\n".join(cell) + "\n"
        deck += "ATOMIC_POSITIONS crystal\n" + "\n".join(positions) + "\n"
        deck += f"K_POINTS automatic\n{mesh} 0 0 0\n"
        deck += "HUBBARD ortho-atomic\nU Ni1-3d 5.0\nU Ni2-3d 5.0\n"
        write_exact(case_dir / "scf.in", deck.encode("ascii"))
        cases.append(f"{case}\t{cfg}\t{variant}")
write_exact(run / "cases.tsv", ("\n".join(cases) + "\n").encode("ascii"))
