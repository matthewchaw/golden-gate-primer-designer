#!/usr/bin/env bash
# Download the raw ligation-fidelity matrices used to build gg_fidelity_data.json.
# Sources (see ../DATA.md for citations):
#   - 3-base (SapI):   potapovneb/ligase-fidelity          (Potapov et al. 2018, NAR)
#   - 4-base generic:  EGF tatapov_data/potapov2018        (Potapov et al. 2018, ACS Syn Bio)
#   - 4-base enzymes:  EGF tatapov_data/pryor2021          (Pryor et al. 2020, PLoS ONE)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p raw && cd raw

LF="https://raw.githubusercontent.com/potapovneb/ligase-fidelity/master/datasets-b3"
TP="https://github.com/Edinburgh-Genome-Foundry/tatapov_data/raw/main"

echo "Fetching 3-base (SapI) matrices..."
for c in 01h-25c 01h-37c 18h-25c 18h-37c; do
  curl -fsSL "$LF/b3-$c.table-overhang_matrix.csv" -o "b3-$c.matrix.csv"
done

echo "Fetching 4-base generic T4 matrices..."
curl -fsSL "$TP/potapov2018/FileS1_01h_25C.xlsx" -o FileS1_01h_25C.xlsx
curl -fsSL "$TP/potapov2018/FileS2_01h_37C.xlsx" -o FileS2_01h_37C.xlsx
curl -fsSL "$TP/potapov2018/FileS3_18h_25C.xlsx" -o FileS3_18h_25C.xlsx
curl -fsSL "$TP/potapov2018/FileS4_18h_37C.xlsx" -o FileS4_18h_37C.xlsx

echo "Fetching 4-base enzyme-specific matrices..."
curl -fsSL "$TP/pryor2021/pone.0238592.s001.xlsx" -o pryor_s001.xlsx   # BsaI
curl -fsSL "$TP/pryor2021/pone.0238592.s002.xlsx" -o pryor_s002.xlsx   # BsmBI
curl -fsSL "$TP/pryor2021/pone.0238592.s004.xlsx" -o pryor_s004.xlsx   # BbsI

echo "Done. Now run:  python3 build_data.py ../gg_fidelity_data.json"
