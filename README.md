# ALP-ttbar Toy MC v3.0 — Preregistration

**Δχ² Profiling of Removed Near-Band Vertices in Displaced Light ALP → e⁺e⁻**

DOI: [10.5281/zenodo.24554495](https://doi.org/10.5281/zenodo.24554495)

## Overview

This preregistration designs a systematic test of whether the squared standardised
distance from the nearest material-band centre (Δχ²\_z) is associated with removal
by the k = 1 % per-tail λ-trimming, and compares the removal sets produced by the
position-only and fit-only tags. Building on the v2.9 finding that *all* removed
vertices are near-band (f\_inter = 0.000 across 50 seeds), v3.0 profiles the
Δχ²\_z distribution of removed versus surviving near-band vertices.

**11 predictions** are preregistered across four investigations (A–D),
of which **4 are Core** (A1, A2, B1, D1).

## Contents

| File | Description |
|------|-------------|
| `ALP-ttbar_Toy-MC_v3.0_Preregistration_DeltaChi2-Profiling-of-Removed-Near-Band-Vertices_2026-11-26.pdf` | Preregistration document (10 pages) |
| `generate_v30_prereg.py` | Python generator (reportlab + matplotlib); produces the PDF and 5 embedded figures |

## Configuration

- Seeds: i = 50–99 (50 seeds), configuration E3 (f = 0.25)
- Sample caps per seed: N\_sig ≤ 50,000; N\_conv ≤ 100,000
- Frozen analysis modules (unchanged from v2.8):

| Module | MD5 |
|--------|-----|
| `endcap_sim.py` | `7daa81b2723a1c13df68ee69b428c2d0` |
| `mtag_v24.py` | `39451a2189d71ec4a9d5990eacb54c6e` |
| `mtag_v22.py` | `a687701efe4476a999e27b32341c8c39` |

## PDF Integrity

```
SHA-256: 59d45017db625bbbac762dae79f7d7ff7c82bf35dd5ef9e6f0331dba9c1f7a3c
```

## DOI Chain (ALP-ttbar Toy MC Series)

| Version | DOI |
|---------|-----|
| v2.8 preregistration | [10.5281/zenodo.24414960](https://doi.org/10.5281/zenodo.24414960) |
| v2.8 post-registration | [10.5281/zenodo.24437855](https://doi.org/10.5281/zenodo.24437855) |
| v2.9 preregistration | [10.5281/zenodo.24466187](https://doi.org/10.5281/zenodo.24466187) |
| v2.9 post-registration | [10.5281/zenodo.24527398](https://doi.org/10.5281/zenodo.24527398) |
| **v3.0 preregistration** | [**10.5281/zenodo.24554495**](https://doi.org/10.5281/zenodo.24554495) |

## Regenerating the PDF

Requires Python 3 with `reportlab`, `matplotlib`, and `numpy`.
The generator uses the DejaVu Sans font family; on Debian/Ubuntu install it with
`sudo apt install fonts-dejavu-core` if not already present.

```bash
pip install reportlab matplotlib numpy
python generate_v30_prereg.py
```

## Author

Won Shik Paik — Independent Researcher, Auckland, New Zealand

## License

This work is released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
