import json, csv, sys, os
import openpyxl

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
OUT = sys.argv[1]

def rc(s):
    c={'A':'T','T':'A','G':'C','C':'G'}
    return ''.join(c[b] for b in reversed(s))

def load_xlsx_matrix(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    col_ohs = [str(x).strip().upper() for x in rows[0][1:] if x is not None]
    overhangs=[]; matrix=[]
    for r in rows[1:]:
        if r[0] is None: continue
        o=str(r[0]).strip().upper()
        if not o or any(ch not in 'ACGT' for ch in o): continue
        matrix.append([int(x) if x is not None else 0 for x in r[1:1+len(col_ohs)]])
        overhangs.append(o)
    return col_ohs, overhangs, matrix

def load_csv_matrix(path):
    rows=list(csv.reader(open(path)))
    col_ohs=[c.strip().upper() for c in rows[0][1:]]
    overhangs=[]; matrix=[]
    for r in rows[1:]:
        if not r or not r[0]: continue
        overhangs.append(r[0].strip().upper())
        matrix.append([int(x) for x in r[1:1+len(col_ohs)]])
    return col_ohs, overhangs, matrix

def canon(col_ohs, overhangs, matrix):
    assert set(col_ohs)==set(overhangs), "row/col sets differ"
    cidx={o:i for i,o in enumerate(col_ohs)}
    return [[row[cidx[o]] for o in overhangs] for row in matrix]

def validate(overhangs, matrix, name):
    idx={o:i for i,o in enumerate(overhangs)}; n=len(overhangs); ok=0; chk=0
    for o in overhangs:
        row=matrix[idx[o]]; p=rc(o)
        if p not in idx: continue
        mx=max(range(n), key=lambda j: row[j]); chk+=1
        if overhangs[mx]==p: ok+=1
    print(f"  {name}: {n} overhangs, correct==argmax {ok}/{chk} ({ok/chk:.0%})")
    assert ok/chk>0.75, f"{name} orientation failed"

def ds_from_xlsx(path,k):
    c,o,m=load_xlsx_matrix(path); m=canon(c,o,m); return o,m
def ds_from_csv(path,k):
    c,o,m=load_csv_matrix(path); m=canon(c,o,m); return o,m

datasets={}
# 3-base (SapI) T4 conditions
for cond,fn in [("01h_25C","b3-01h-25c"),("01h_37C","b3-01h-37c"),("18h_25C","b3-18h-25c"),("18h_37C","b3-18h-37c")]:
    o,m=ds_from_csv(os.path.join(D,fn+".matrix.csv"),3)
    validate(o,m,"b3_"+cond); datasets["b3_"+cond]={"k":3,"overhangs":o,"matrix":m}
# 4-base T4 conditions
for cond,fn in [("01h_25C","FileS1_01h_25C"),("01h_37C","FileS2_01h_37C"),("18h_25C","FileS3_18h_25C"),("18h_37C","FileS4_18h_37C")]:
    o,m=ds_from_xlsx(os.path.join(D,fn+".xlsx"),4)
    validate(o,m,"b4_"+cond); datasets["b4_"+cond]={"k":4,"overhangs":o,"matrix":m}
# 4-base enzyme-specific (Pryor 2021, 1h 37C)
for enz,fn in [("BsaI","pryor_s001"),("BsmBI","pryor_s002"),("BbsI","pryor_s004")]:
    o,m=ds_from_xlsx(os.path.join(D,fn+".xlsx"),4)
    validate(o,m,enz); datasets[enz]={"k":4,"overhangs":o,"matrix":m}

data={"meta":{
    "sources":{
      "b3":"Potapov et al. 2018 NAR, 3-base overhangs (potapovneb/ligase-fidelity)",
      "b4":"Potapov et al. 2018 ACS Synth Biol, 4-base overhangs (FileS1-4, via EGF tatapov_data)",
      "enzyme":"Pryor et al. 2020 PLoS ONE, enzyme-specific 4-base, 1 h/37 °C (via EGF tatapov_data)"},
    "note":"matrix[i][j] = ligation read count of overhang i (row) to overhang j (col); correct partner = reverse complement."},
  "datasets":datasets}
with open(OUT,"w") as f: json.dump(data,f,separators=(",",":"))
print("datasets:",list(datasets.keys()))
print("wrote",OUT,os.path.getsize(OUT),"bytes")
