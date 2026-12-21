# NiTiO3 exchange benchmark: input files, total energies and analysis scripts

[![DOI](https://zenodo.org/badge/github/1505553066.svg)](https://doi.org/10.5281/zenodo.25487276)

Data and code for the manuscript

> N. Paran, *First-principles calculations favour the other branch of a degenerate neutron spin model of ilmenite NiTiO3*, submitted to *Physica B: Condensed Matter* (2026).

All DFT calculations were run with Quantum ESPRESSO 7.2 on TRUBA (TÜBİTAK ULAKBİM). Every number in Tables 1–5, Figs. 2–6 and the Supplementary Material can be traced to a file listed below.

## Layout

| Folder | Content |
|---|---|
| `data/NiTiO3_*` | One folder per calculation campaign: `scf.in` / `scf.out` (or `hp.in` / `hp.out`, `projwfc.out`), SLURM scripts, case lists, input checksums, job accounting, collection scripts and result summaries (`*_result.txt`). |
| `data/truba_scripts/` | Generators and collectors run at the top level of the TRUBA project folder (`gap.py`, `hubE.py`, `rev_result.py`, …) and their outputs. |
| `code/lswt/` | Linear spin-wave code (`lswt_nto.py`, Colpa method, four-sublattice magnetic cell) and the tables it produced (`tables/*.csv`). |
| `code/analysis/` | Ni–Ni shell geometry (`geom_nto.py`), four-state mapping check (`cfgcheck.py`), 18-configuration fits (`fit14.py`, `fit18.py`, `fit7.py`). |
| `figures/` | Scripts for Figs. 1–5 and S3; `fig1/` also holds the magnetic-cell CIF, the VESTA file and the VESTA render used in Fig. 1(a). |

Files larger than 200 kB and all `*.xml` files are gzip-compressed (`*.gz`); the per-orbital PDOS files of each setting are packed in `data/NiTiO3_pdos_v40/<setting>/<setting>_pdos_atm.tar.gz`. Run `find . -name '*.gz' ! -name '*.tar.gz' -exec gunzip -k {} +` before re-running the analysis scripts. Wavefunctions, charge densities, HSE restart files and pseudopotentials are not included (pseudopotential names and checksums are in the `scf.in` files and `pseudo.sha256`).

## Four-state energies → manuscript

Configurations: `cfg01` FM, `cfg02` A-type (experimental order), `cfg03` N1, `cfg04` N2 (20-atom cell, experimental 100 K structure of Dey et al., PRB 103, 134438 (2021)).

| Manuscript row | Files (`data/…`) |
|---|---|
| Table 2, PAW, *U*_Ni = 5.0 eV | A, N1: `NiTiO3_geometry_v22/v0_u5_afm`, `v0_u5_cfg03`; FM, N2: `NiTiO3_v0_exchange_v27/v0_u5_fm`, `v0_u5_cfg04` |
| Table 2, PAW, *U*_Ni = 6.61 eV | `NiTiO3_v0_exchange_v28/v0_u661_cfg01–04` |
| Table 2, + *U*_Ti = 2 eV | `NiTiO3_rev_v41/r_ti2_cfg01–04` |
| Table 2, + *U*_Ti = 4 eV | `NiTiO3_k2_v29/v0_ti4_cfg02, cfg03`; `NiTiO3_k2_v30/v0_ti4_cfg01, cfg04` |
| Table 2, + *U*_Ti = 6 eV | `NiTiO3_k2_v30/v0_ti6_cfg02, cfg03`; `NiTiO3_rev_v41/r_ti6_cfg01, cfg04` |
| Table 2, + *U*_O-2p = 6 eV | `NiTiO3_k2_v29/v0_op6_cfg02, cfg03`; `NiTiO3_rev_v41/r_op6_cfg01, cfg04` |
| Table 2, *U*_Ni = 5.0 + *U*_Ti = 4 eV | `NiTiO3_rev_v41/r_n5ti4_cfg01–04` |
| Table 2, *U*_Ni = 5.0 + *U*_Ti = 3.3 eV | `NiTiO3_rev_v44/r_n5ti33_cfg01–04` |
| Table 4, NC PBE | `NiTiO3_ncpbe_v32/nc_pbe_cfg02, cfg03`; `NiTiO3_nc4_v34/nc_pbe_cfg01, cfg04` |
| Table 4, NC PBE+*U* 5.0 eV | `NiTiO3_rev_v42/nc_u5_cfg01–04` |
| Table 4, NC PBE+*U* 6.61 eV | `NiTiO3_hse_v31/nc_u661_cfg02, cfg03`; `NiTiO3_nc4_v34/nc_u661_cfg01, cfg04` (`nc_chain.py` → `v34_result.txt`) |
| Table 4, HSE06, *q* 1×1×1 | `NiTiO3_rev_v43/hq1_f200_cfg01–04` (the `hq1_f400_*` runs were killed for memory and are not used) |
| Table 4, HSE06, *q* 2×2×2 | `NiTiO3_hse_v37/nc_hse_cfg02`; `NiTiO3_hse_v38/nc_hse_cfg01, cfg03, cfg04` (`hse4.py` → `v38_result.txt`) |
| NC cutoff test (120/480 Ry) | `NiTiO3_ncconv_v39/nc_e120_cfg01–04` |
| Collected PAW revision values | `truba_scripts/rev_result.py` → `rev_final.txt` |

## Other quantities

| Quantity | Files |
|---|---|
| Linear-response *U*_Ni = 6.605 eV | `data/NiTiO3_hp_v26v/V0/merge/hp_v0.Hubbard_parameters.dat` |
| Kohn–Sham gaps | `data/truba_scripts/gap.py` → `gap_result.txt` |
| Hubbard energy decomposition; Ti-3d occupation terms (Sec. 3.2) | `data/truba_scripts/hubE.py` → `hubE_result.txt`; `data/NiTiO3_rev_v41/r_ti001_cfg02, cfg03` |
| Orbital descriptors (Table 3) and PDOS (Supplementary Fig. S2) | `data/NiTiO3_pdos_v40/` (`truba_scripts/pdos_an.py`, `v40_result.txt`) |
| 18-configuration mapping (Supplementary S1) | `data/NiTiO3_mapping_v19/` and `data/NiTiO3_mapping_v15r/` (checks); fit: `code/analysis/fit18.py` |
| Magnon energies and intensities, mirror model, contrast *C* (Sec. 3.5, Fig. 5, Table 5) | `code/lswt/lswt_nto.py` → `code/lswt/tables/nto_*.csv` |

## Figures

| Figure | Script | Notes |
|---|---|---|
| Fig. 1 | `figures/fig1/fig1_NiTiO3.py` | Panel (a) is the VESTA render `fig1a_vesta.png` of `NiTiO3_magcell_2c_v3.vesta` (arrow colours and bond radius 0 set in the VESTA GUI). |
| Fig. 2 | `figures/fig2_onsite.py` | Four-state energies typed from the result files above. |
| Figs. 3, 4, 5 | `figures/fig3_fig4_fig5.py` | Recorded analysis cells; run from `code/lswt/tables/`. The original run used a figure-style helper that is replaced by stubs, so fonts may differ. |
| Fig. 6 | `figures/figS3_sqw.py` | Same remark (script name kept from an earlier draft, where this was Fig. S3). |

Numbering follows the submitted version (v1.0.2 of this archive). Earlier archives used draft numbering: in v1.0.0 Table 4 was Table 3, and in v1.0.0–v1.0.1 Fig. 6 was Supplementary Fig. S3.

## Conventions

H = Σ_bonds *J* **S**_i·**S**_j + *D* Σ_i (*S*_i^z)², each bond counted once, *J* > 0 antiferromagnetic, *S* = 1. Energies in the result files are per formula unit or per cell as stated in each file; the manuscript quotes meV per Ni.

## Licence

Data: CC BY 4.0 (`LICENSE`). Code (`code/`, `figures/`, `data/**/*.py`, `data/**/*.sh`): MIT (`code/LICENSE`).

## How to cite

Cite the manuscript and this dataset:

N. Paran, *NiTiO3 exchange benchmark: input files, total energies and analysis scripts* [dataset], Zenodo, 2026. Version 1.0.2 (submitted version): https://doi.org/10.5281/zenodo.25489928; earlier versions 1.0.1: https://doi.org/10.5281/zenodo.25489562, 1.0.0: https://doi.org/10.5281/zenodo.25487277 (all versions: https://doi.org/10.5281/zenodo.25487276).
