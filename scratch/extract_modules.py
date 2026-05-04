import pandas as pd
import os
import json

raw_dir = r'c:\Users\ASUS\pfa-student-prediction\data\raw'
files = [f for f in os.listdir(raw_dir) if f.endswith('.xlsx')]

filiere_mapping = {}

for f in files:
    path = os.path.join(raw_dir, f)
    # The filiere name can be inferred from filename or from the first row
    # Let's try to find headers at row 3
    df = pd.read_excel(path, header=None)
    headers = df.iloc[3].tolist()
    
    # We want modules between 'Absences S1' and 'Moyenne\nSEMESTRE 1'
    # and between 'Absences S2' and 'Moyenne\nSEMESTRE 2'
    
    try:
        abs_s1_idx = headers.index('Absences S1')
        moy_s1_idx = -1
        for i, h in enumerate(headers):
            if isinstance(h, str) and 'Moyenne' in h and 'SEMESTRE 1' in h:
                moy_s1_idx = i
                break
        
        abs_s2_idx = headers.index('Absences S2')
        moy_s2_idx = -1
        for i, h in enumerate(headers):
            if isinstance(h, str) and 'Moyenne' in h and 'SEMESTRE 2' in h:
                moy_s2_idx = i
                break
        
        s1_modules = headers[abs_s1_idx+1 : moy_s1_idx]
        s2_modules = headers[abs_s2_idx+1 : moy_s2_idx-1] # -1 to exclude PFA 2 usually
        pfa_idx = -1
        for i, h in enumerate(headers):
            if isinstance(h, str) and 'PFA' in h:
                pfa_idx = i
                break
        
        filiere_name = f.split('.')[0].upper()
        if filiere_name == 'ITE_GENIE_INFO': filiere_name = 'GI' # or ITE?
        elif filiere_name == 'CCN_CYBERSEC': filiere_name = 'CCN'
        elif filiere_name == 'GEE_GENIE_ELECTRIQUE': filiere_name = 'G2E'
        elif filiere_name == 'GENIE_CIVIL': filiere_name = 'GC'
        elif filiere_name == 'GENIE_INDUSTRIEL': filiere_name = 'GInd'
        elif filiere_name == 'ISIC': filiere_name = 'ISIC'

        filiere_mapping[filiere_name] = {
            "S1": [m for m in s1_modules if isinstance(m, str)],
            "S2": [m for m in s2_modules if isinstance(m, str)],
            "PFA": headers[pfa_idx] if pfa_idx != -1 else "PFA"
        }
    except Exception as e:
        print(f"Error processing {f}: {e}")

print(json.dumps(filiere_mapping, indent=2, ensure_ascii=False))
