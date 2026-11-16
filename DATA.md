# Data provenance

`gg_fidelity_data.json` contains overhang–overhang ligation count matrices derived from
published high-throughput T4 DNA ligase fidelity studies. Each dataset is a square matrix
`M` where `M[i][j]` is the number of sequencing-observed ligation events between overhang
`i` (row) and overhang `j` (column); the correct (Watson–Crick) partner of `i` is its
reverse complement. These are the same experimental data used by NEB's Ligase Fidelity
Viewer.

## Sources

**3-base overhangs (SapI)** — four T4 conditions (1 h/18 h × 25 °C/37 °C)
- Potapov V., Ong J.L., Langhorst B.W., et al. *A single-molecule sequencing assay for the
  comprehensive profiling of T4 DNA ligase fidelity and bias during DNA end-joining.*
  **Nucleic Acids Research** 46(13):e79 (2018). doi:10.1093/nar/gky303 (open access).
- Matrices obtained from the authors' repository
  [`potapovneb/ligase-fidelity`](https://github.com/potapovneb/ligase-fidelity)
  (`datasets-b3/b3-*.table-overhang_matrix.csv`).

**4-base overhangs, generic T4** — four conditions (1 h/18 h × 25 °C/37 °C)
- Potapov V., Ong J.L., Kucera R.B., et al. *Comprehensive Profiling of Four-Base Overhang
  Ligation Fidelity by T4 DNA Ligase and Application to DNA Assembly.* **ACS Synthetic
  Biology** 7(11):2665–2674 (2018). doi:10.1021/acssynbio.8b00333.
- Supplementary files `FileS1–FileS4`, mirrored by the Edinburgh Genome Foundry at
  [`Edinburgh-Genome-Foundry/tatapov_data`](https://github.com/Edinburgh-Genome-Foundry/tatapov_data)
  (`potapov2018/`).

**4-base overhangs, enzyme-specific (BsaI, BsmBI, BbsI)** — 1 h/37 °C
- Pryor J.M., Potapov V., Kucera R.B., et al. *Enabling one-pot Golden Gate assemblies of
  unprecedented complexity using data-optimized assembly design.* **PLoS ONE**
  15(9):e0238592 (2020). doi:10.1371/journal.pone.0238592 (CC BY 4.0).
- Supplementary files `pone.0238592.s001` (BsaI), `s002` (BsmBI), `s004` (BbsI), mirrored
  at [`Edinburgh-Genome-Foundry/tatapov_data`](https://github.com/Edinburgh-Genome-Foundry/tatapov_data)
  (`pryor2021/`).

## Terms

These matrices are redistributed here for research use with attribution. The PLoS ONE data
is CC BY 4.0; the NAR data is open access. If you use this tool's fidelity output in
published work, please cite the papers above. The *code* in this repository is MIT-licensed
(see LICENSE); that license does not extend to the underlying experimental data, which
remains the work of its original authors.

## Fidelity calculation

For a set of junction overhangs `O`, the pot contains every `o ∈ O` and its reverse
complement. For each `o`:

```
fidelity(o) = M[o][rc(o)] / Σ_{p ∈ O} ( M[o][p] + M[o][rc(p)] )
```

and the overall set fidelity is the product of `fidelity(o)` over all junctions. The tool
selects overhangs to maximize this product, subject to uniqueness and non-cross-reactivity
constraints.
