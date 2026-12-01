# Golden Gate Primer Designer

A single-page web tool that converts a set of **Gibson Assembly fragments** (fragments
that share ~50 bp overlaps with their neighbors) into a **Golden Gate Assembly** — it
picks a unique, high-fidelity Type IIS overhang *inside each existing overlap* and
designs the PCR primers that add the enzyme sites, so the plasmid is reconstituted
**scarlessly**. Similar in spirit to NEB's SplitSet / Golden Gate Assembly tool, but it
starts from fragments you already have.

No install, no build step, no backend — it's one HTML file plus a data file.

## What it does

1. **Finds the overlaps.** For each neighboring pair of fragments it takes the longest
   suffix of one that equals the prefix of the next (the identical region Gibson uses).
   Circular (plasmid) and linear topologies are supported.
2. **Chooses fusion sites.** Every window of the overhang length inside each overlap is a
   candidate. Because the overhang lies in the *shared* region, both neighbors expose
   complementary overhangs and the junction is seamless. The tool selects one overhang per
   junction so the set is mutually unique, non-palindromic, and non-cross-reactive, and it
   maximizes the predicted ligation fidelity of the whole set.
3. **Designs primers.** Each primer is `pad · recognition site · spacer · [overhang +
   annealing]`. The overhang bases are template-derived, so the whole annealing region
   binds from cycle one; T<sub>m</sub> is computed with nearest-neighbor thermodynamics.
4. **Flags problems.** Internal recognition sites (which would be cut during assembly) are
   detected on both strands; low-fidelity sets and clamped (too-short) annealing regions
   are warned about. A copyable CSV order table is produced, along with a comma-separated
   **overhang set** list ready to paste into NEB's Ligase Fidelity Viewer.

## Enzymes

| Enzyme | Site | Overhang | Notes |
|--------|------|----------|-------|
| **SapI** (LguI) | `GCTCTTC` | 3 nt | default |
| **BsaI** | `GGTCTC` | 4 nt | BsaI-HFv2 |
| **BsmBI / Esp3I** | `CGTCTC` | 4 nt | BsmBI-v2 |
| **BbsI** (BpiI) | `GAAGAC` | 4 nt | BbsI-HFv2 |
| **PaqCI / AarI** | `CACCTGC` | 4 nt | |
| **BtgZI** | `GCGATG` | 4 nt | long spacer |

## Overhang fidelity

Fidelity is computed from **measured T4 DNA ligase ligation data**, the same experimental
data behind NEB's Ligase Fidelity Viewer. For each junction overhang *o*, fidelity is the
correct-partner ligation count `M[o][revcomp(o)]` divided by the sum of *o*'s ligation
counts to **every end present in the pot** (each junction's overhang *and* its reverse
complement). Per-junction fidelities multiply into the overall **set fidelity %**, and the
overhang selection maximizes it.

Datasets included (`gg_fidelity_data.json`):

- **Enzyme-specific** 4-base matrices for **BsaI, BsmBI, BbsI** (Pryor et al. 2020, 1 h/37 °C).
- **Generic T4** 4-base matrices for all four conditions (25/37 °C × 1/18 h) — used for
  PaqCI/BtgZI and whenever you pick a condition explicitly.
- **3-base** matrices for **SapI**, all four T4 conditions (Potapov et al. 2018).

If the data file fails to load (e.g. opening `index.html` directly over `file://`, where
browsers block `fetch`), the tool transparently falls back to a sequence-divergence
mismatch model and labels the result as such. For critical assemblies, cross-check the
chosen overhang set in the [NEB Ligase Fidelity Viewer](https://tools.neb.com/~potapov/ligase-fidelity-viewer/).

See **[DATA.md](DATA.md)** for full data provenance and citations.

## Usage

Because the page loads its fidelity data with `fetch`, serve it over HTTP rather than
opening the file directly:

```bash
# from the repo root
python3 -m http.server 8000
# then open http://localhost:8000/
```

Or publish it with **GitHub Pages** (Settings → Pages → deploy from the default branch,
root) and use the resulting URL. Paste your fragments (FASTA, in assembly order, same
strand), pick the enzyme, and click **Design primers**. A built-in example loads on first
visit.

## Synthetic fragments (PCR fallback)

Every run also outputs a **"Synthetic fragments (gBlock-ready)"** section: the complete
double-stranded PCR product for each segment — primer tails, Type IIS site, spacer,
overhang, and body on both ends. These are exactly the sequences a PCR would produce, so
if an amplification fails you can order that segment as synthetic DNA (gBlock / gene
fragment) and the Golden Gate reaction proceeds unchanged. The section gives length and GC
per fragment and a one-click **FASTA** export; in multi-variant mode the fragments are
deduplicated across variants with a "Used in" column. (Each synthetic fragment begins with
its forward primer and ends with the reverse complement of its reverse primer — same
product, no PCR.)

## Reusing primers across plasmid variants

If you build several versions of the same plasmid that share most fragments, switch
**Mode** to **"Multiple variants"** and paste each version, separated by a line starting
with `#` (the variant name):

```
# WT
>F1
...
>F2
...
# Variant_A
>F1
...
>F2_A
...
```

The tool treats the **junction** (not the fragment) as the unit of reuse. It collects the
distinct junctions across all variants — a junction being shared when its overlap sequence
is identical — and assigns **one overhang per junction, once, globally**, so that:

- a junction shared between variants carries the **same overhang everywhere**, and any
  primer whose entire annealing region falls in shared sequence is **identical and reused**;
- overhangs that co-occur within a variant are kept mutually high-fidelity, and selection
  maximizes the **worst variant's** set fidelity (so every version assembles cleanly).

The output is a **deduplicated primer set** with a "Used in" column showing which variants
each primer serves, plus per-variant fidelity and a shared-vs-unique junction table. This
is the MoClo positional-socket idea made scarless: each junction's overhang defines a
"socket," and any part built to that socket drops into any variant that uses it. Keep
junction boundaries in regions conserved across variants so shared overhangs stay scarless.

## Regenerating the data

The committed `gg_fidelity_data.json` is derived from published supplementary datasets.
To rebuild it from source:

```bash
cd scripts
./fetch_data.sh          # downloads the raw matrices (needs curl)
python3 -m pip install openpyxl
python3 build_data.py ../gg_fidelity_data.json
```

## License

Code: **MIT** (see [LICENSE](LICENSE)). The ligation-fidelity datasets are from published
work by Potapov et al. and Pryor et al. — see [DATA.md](DATA.md) for citations and terms.
