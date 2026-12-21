"""Remove disposable wavefunctions after the last successful consumer of a QE run."""

import argparse
from pathlib import Path
import re
import stat
from xml.etree import ElementTree as ET


PROJECT_ROOT = Path("/arf/scratch/nparan/NiTiO3")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def clean(case_dir, prefix, stdout, exit_code):
    require(re.fullmatch(r"[A-Za-z0-9_-]+", prefix), f"Invalid QE prefix: {prefix}")
    require(case_dir.is_relative_to(PROJECT_ROOT) and case_dir != PROJECT_ROOT,
            f"Expected a dedicated NiTiO3 run directory: {case_dir}")
    work = case_dir / "work"
    save = work / f"{prefix}.save"
    xml_path = save / "data-file-schema.xml"
    for path in (work, save, xml_path, stdout, exit_code):
        require(path.resolve(strict=True) == path, f"Expected a direct path: {path}")
    require(work.is_dir() and save.is_dir(), f"Invalid QE work directory: {save}")
    require(all(path.is_file() for path in (xml_path, stdout, exit_code)), f"Missing QE files: {case_dir}")
    require(exit_code.read_bytes().strip() == b"0", f"QE exit status is nonzero: {exit_code}")
    require("JOB DONE." in stdout.read_text(encoding="ascii", errors="replace"), f"Missing QE footer: {stdout}")
    xml = ET.parse(xml_path).getroot()
    require(xml.findtext("input/control_variables/prefix") == prefix, f"Unexpected QE prefix: {xml_path}")
    require(xml.findtext("exit_status") == "0", f"XML exit status is nonzero: {xml_path}")
    convergence = "output/convergence_info"
    require(xml.findtext(f"{convergence}/scf_conv/convergence_achieved") == "true",
            f"SCF did not converge: {xml_path}")
    calculation = xml.findtext("input/control_variables/calculation")
    require(calculation in {"scf", "relax", "vc-relax"}, f"Unsupported QE calculation: {calculation}")
    if calculation != "scf":
        require(xml.findtext(f"{convergence}/opt_conv/convergence_achieved") == "true",
                f"Structural relaxation did not converge: {xml_path}")
    density = (save / "charge-density.hdf5", save / "charge-density.dat")
    require(any(path.is_file() and not path.is_symlink() and path.stat().st_size > 0 for path in density),
            f"Missing saved charge density: {save}")

    collected = re.compile(r"wfc(?:up|dw)?[0-9]+\.(?:hdf5|dat)")
    distributed = re.compile(rf"{re.escape(prefix)}\.wfc[0-9]*(?:\.(?:hdf5|dat))?")
    count, size = 0, 0
    for folder, pattern in ((work, distributed), (save, collected)):
        for path in folder.iterdir():
            if not pattern.fullmatch(path.name):
                continue
            info = path.lstat()
            if stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                path.unlink()
                count += 1
                size += info.st_blocks * 512
    print(f"Wavefunction cleanup: {prefix}: {count} files, {size / 1e9:.3f} GB", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", help="The QE prefix in the current calculation directory")
    parser.add_argument("--stdout", default="scf.out", help="Final pw.x output within the current directory")
    parser.add_argument("--exit-file", default="qe_exit_code.txt", help="Exit-code file within the current directory")
    args = parser.parse_args()
    directory = Path.cwd().resolve(strict=True)
    for name in (args.stdout, args.exit_file):
        if Path(name).name != name or name in {"", ".", ".."}:
            parser.error("Use filenames in the current directory")
    clean(directory, args.prefix, directory / args.stdout, directory / args.exit_file)


if __name__ == "__main__":
    main()
