"""Verify a completed energy-only SCF before disposable-wavefunction cleanup."""
import json
import math
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

def check(xml, stdout, plan, case):
    assert xml.findtext("exit_status") == "0" and "JOB DONE." in stdout
    assert "convergence has been achieved" in stdout
    conv = xml.find("output/convergence_info/scf_conv")
    assert conv.findtext("convergence_achieved") == "true"
    error = 2 * float(conv.findtext("scf_error"))
    assert math.isfinite(error) and error <= 1e-8
    assert xml.findtext("input/control_variables/prefix") == case["case"]
    hubbard = xml.find("input/dft/dftU")
    assert hubbard.findtext("U_projection_type") == "ortho-atomic"
    terms = hubbard.findall("Hubbard_U")
    assert {(x.attrib["specie"],x.attrib["label"]) for x in terms} == {("Ni1","3d"),("Ni2","3d")}
    assert all(abs(float(x.text)*27.211386245988-float(plan["U_input_eV"]))<1e-6 for x in terms)
    for key, expected in (("ecutwfc",90),("ecutrho",1200)):
        assert abs(2*float(xml.findtext("output/basis_set/"+key))-expected)<1e-8
    for key, refkey in (("cell","cell_bohr"),("atomic_positions","atomic_positions_bohr")):
        rows = list(xml.find("output/atomic_structure/"+key))
        expected = plan[refkey]
        assert len(rows)==len(expected)
        assert all(abs(float(a)-b)<1e-8 for row,ref in zip(rows,expected) for a,b in zip(row.text.split(),ref))
    moment_rows = xml.find("output/magnetization/Scalar_Site_Magnetic_Moments")
    moments = {int(x.attrib["atom"]):float(x.text) for x in moment_rows}
    values = [moments[i] for i in plan["Ni_sites"]]
    assert all(math.isfinite(v) and abs(v)>=1 for v in values)
    signs = "".join("+" if v>0 else "-" for v in values)
    assert signs in {case["spins"],case["spins"].translate(str.maketrans("+-","-+"))}
    energy = float(xml.findtext("output/total_energy/etot"))
    marked = re.findall(r"^!\s+total energy\s+=\s+([+-]?[\d.]+)\s+Ry",stdout,re.M)
    assert math.isfinite(energy) and marked and abs(float(marked[-1])-2*energy)<=6e-9
    return {"status":"SCF_AND_SPINS_VERIFIED","energy_Ha":energy,"scf_error_Ry":error,"Ni_spins":signs,"Ni_moments_muB":values}

if __name__ == "__main__":
    name = sys.argv[1]
    root = Path(__file__).resolve().parent
    plan = json.loads((root/"source.json").read_bytes())
    case, = [row for row in plan["cases"] if row["case"]==name]
    folder = root/name
    assert (folder/"qe_exit_code.txt").read_text().strip()=="0"
    xml = ET.parse(folder/f"work/{name}.save/data-file-schema.xml").getroot()
    result = check(xml,(folder/"scf.out").read_text(errors="replace"),plan,case)
    (folder/"verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
