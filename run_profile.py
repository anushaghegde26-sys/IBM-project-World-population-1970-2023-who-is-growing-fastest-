"""
Full dataset profile analysis — builds the 'Dataset Profile' section.
Covers: file format, encoding, separator, head/tail/sample,
shape, granularity, primary key, column meanings,
one-row walkthrough, and research questions.
"""
import pandas as pd, numpy as np, os, csv, json

path = 'archive/world_population_data.csv'

# ── 1. FILE-LEVEL CHECKS ──────────────────────────────────────
size_kb  = os.path.getsize(path) / 1024
file_ext = os.path.splitext(path)[1]

# Encoding: read raw bytes and sniff
with open(path, 'rb') as f:
    raw = f.read()

# Simple BOM / encoding sniff without chardet
if raw.startswith(b'\xef\xbb\xbf'):
    encoding = 'UTF-8-BOM'
else:
    # try decoding
    for enc in ['utf-8', 'latin-1', 'cp1252']:
        try:
            raw.decode(enc)
            encoding = enc.upper()
            break
        except:
            pass

# Separator sniff
with open(path, 'r', encoding='latin-1') as f:
    sample = f.read(2000)
dialect = csv.Sniffer().sniff(sample)
separator = repr(dialect.delimiter)

# ── 2. LOAD DATA ──────────────────────────────────────────────
df = pd.read_csv(path, encoding='latin-1')
df['growth_rate'] = df['growth rate'].str.replace('%','').astype(float)
df['world_pct']   = df['world percentage'].str.replace('%','').astype(float)
df = df.drop(columns=['growth rate','world percentage'])

area_col    = [c for c in df.columns if 'area'    in c][0]
density_col = [c for c in df.columns if 'density' in c][0]

rows, cols = df.shape
size_cells  = rows * cols

# ── 3. HEAD / TAIL / SAMPLE ───────────────────────────────────
head_df   = df.head(5)
tail_df   = df.tail(5)
sample_df = df.sample(10, random_state=42)

# ── 4. PRIMARY KEY CHECK ─────────────────────────────────────
pk_rank    = df['rank'].is_unique
pk_cca3    = df['cca3'].is_unique
pk_country = df['country'].is_unique

# ── 5. POPULATION YEARS COVERAGE ─────────────────────────────
pop_cols = ['1970 population','1980 population','1990 population','2000 population',
            '2010 population','2015 population','2020 population','2022 population',
            '2023 population']

# ── 6. ONE ROW WALKTHROUGH (India — row 0) ───────────────────
row0 = df.iloc[0]

# ── 7. CONTINENT COVERAGE ────────────────────────────────────
cont_counts = df['continent'].value_counts().to_dict()
total_countries = df['country'].nunique()

print('=== PROFILE ===')
print(f'File     : {path}')
print(f'Size     : {size_kb:.1f} KB')
print(f'Format   : CSV ({file_ext})')
print(f'Encoding : {encoding}')
print(f'Separator: {separator}')
print(f'Shape    : {rows} rows × {cols} columns')
print(f'Size     : {size_cells:,} cells')
print()
print('HEAD:')
print(head_df[['rank','cca3','country','continent','2023 population','growth_rate']].to_string())
print()
print('TAIL:')
print(tail_df[['rank','cca3','country','continent','2023 population','growth_rate']].to_string())
print()
print('SAMPLE(10):')
print(sample_df[['rank','cca3','country','continent','2023 population','growth_rate']].to_string())
print()
print('PRIMARY KEY:')
print(f'  rank    unique: {pk_rank}')
print(f'  cca3    unique: {pk_cca3}')
print(f'  country unique: {pk_country}')
print()
print('CONTINENT COVERAGE:')
for k,v in sorted(cont_counts.items(), key=lambda x:-x[1]):
    print(f'  {k:<20}: {v}')
print(f'  TOTAL: {total_countries}')
print()
print('ONE ROW WALKTHROUGH (row 0):')
for c in df.columns:
    print(f'  {c:<25}: {row0[c]}')

# Save to JSON for use in HTML builder
out = {
    'file': {
        'path': path, 'size_kb': round(size_kb,1),
        'format': 'CSV', 'encoding': encoding,
        'separator': dialect.delimiter, 'rows': rows, 'cols': cols,
        'size_cells': size_cells
    },
    'head':   head_df.to_dict(orient='records'),
    'tail':   tail_df.to_dict(orient='records'),
    'sample': sample_df.to_dict(orient='records'),
    'pk': {'rank': pk_rank, 'cca3': pk_cca3, 'country': pk_country},
    'cont_counts': cont_counts,
    'row0': {c: (int(v) if isinstance(v,(np.integer,)) else
                 float(v) if isinstance(v,(np.floating,)) else str(v))
             for c,v in row0.items()},
    'pop_years': [int(c.split()[0]) for c in pop_cols],
    'total_countries': int(total_countries),
}

import io as _io
class NpEnc(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, np.integer): return int(o)
        if isinstance(o, np.floating): return float(o)
        return super().default(o)

with open('output/profile_data.json','w') as f:
    json.dump(out, f, cls=NpEnc)

print('\nSaved to output/profile_data.json')
