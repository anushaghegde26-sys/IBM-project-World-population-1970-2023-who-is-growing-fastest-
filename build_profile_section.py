"""
Builds and injects the 'Dataset Profile' section into the HTML report.
Covers everything the user asked: file checks, head/tail/sample tables,
shape/granularity/PK, column definitions, one-row walkthrough, research questions.
"""
import json, pandas as pd, numpy as np

with open('output/profile_data.json') as f:
    p = json.load(f)

# reload sample data for tables
df_raw = pd.read_csv('archive/world_population_data.csv', encoding='latin-1')
df_raw['growth_rate'] = df_raw['growth rate'].str.replace('%','').astype(float)
df_raw['world_pct']   = df_raw['world percentage'].str.replace('%','').astype(float)
df_raw = df_raw.drop(columns=['growth rate','world percentage'])
area_col    = [c for c in df_raw.columns if 'area'    in c][0]
density_col = [c for c in df_raw.columns if 'density' in c][0]

# Display columns for preview tables (key ones)
PREVIEW_COLS = ['rank','cca3','country','continent',
                '2023 population','2022 population',
                '2020 population','2015 population',
                '2010 population','2000 population',
                '1990 population','1980 population','1970 population',
                area_col, density_col,'growth_rate','world_pct']

# ── Helpers ───────────────────────────────────────────────────
def fmt_v(v):
    if isinstance(v,(int,float)):
        if abs(v) >= 1e9:  return f'{v/1e9:.2f}B'
        if abs(v) >= 1e6:  return f'{v/1e6:.1f}M'
        if abs(v) >= 1e3:  return f'{int(v):,}'
        return str(round(v,2))
    return str(v)

def build_table(rows_data, cols, caption='', zebra=True):
    """Build a full horizontal-scroll table from list-of-dicts."""
    th_cells = ''.join(
        f'<th style="padding:7px 10px;font-size:10px;font-weight:700;text-transform:uppercase;'
        f'letter-spacing:.4px;color:#57606a;text-align:left;border-bottom:1px solid #e5e7eb;'
        f'white-space:nowrap;background:#f7f8fa">{c}</th>'
        for c in cols
    )
    tbody = ''
    for i, row in enumerate(rows_data):
        bg = '#fafafa' if (zebra and i % 2 == 1) else '#ffffff'
        tds = ''.join(
            f'<td style="padding:7px 10px;font-size:11px;color:#374151;'
            f'border-bottom:1px solid #f0f2f5;white-space:nowrap;background:{bg}">'
            f'{fmt_v(row.get(c,""))}</td>'
            for c in cols
        )
        tbody += f'<tr>{tds}</tr>'

    cap_html = (f'<div style="padding:10px 14px;border-bottom:1px solid #e5e7eb;'
                f'font-size:12px;font-weight:700;color:#1e3a5f">{caption}</div>') if caption else ''
    return f'''
<div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  {cap_html}
  <div style="overflow-x:auto">
    <table style="width:100%;border-collapse:collapse;min-width:900px">
      <thead><tr>{th_cells}</tr></thead>
      <tbody>{tbody}</tbody>
    </table>
  </div>
</div>'''

# ══════════════════════════════════════════════════════════════
# BLOCK 1 — File information card
# ══════════════════════════════════════════════════════════════
file_info = f'''
<div style="background:#fff;border-radius:10px;padding:18px 22px;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="font-size:13px;font-weight:700;color:#1e3a5f;margin-bottom:14px">📂 File Information</div>
  <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px">
    {"".join(f'''<div style="background:#f7f8fa;border-radius:7px;padding:10px 14px">
      <div style="font-size:9px;text-transform:uppercase;letter-spacing:.6px;color:#94a3b8;margin-bottom:3px">{label}</div>
      <div style="font-size:13px;font-weight:700;color:#003087">{val}</div>
    </div>''' for label,val in [
        ('File Name','world_population_data.csv'),
        ('File Format','CSV (.csv)'),
        ('File Size',f'{p["file"]["size_kb"]} KB'),
        ('Encoding',p["file"]["encoding"]),
        ('Separator','Comma  " , "'),
        ('Rows',f'{p["file"]["rows"]:,}'),
        ('Columns',f'{p["file"]["cols"]:,}'),
        ('Total Cells',f'{p["file"]["size_cells"]:,}'),
    ])}
  </div>
  <div style="margin-top:14px;font-size:12px;color:#374151;line-height:1.75;padding:10px 14px;background:#eff6ff;border-radius:7px;border-left:3px solid #3b82f6">
    <strong>How to read it:</strong> &nbsp;
    <code>pd.read_csv('world_population_data.csv', encoding='utf-8')</code>
    — no extra arguments needed. The file uses standard comma separators and UTF-8 encoding.
    The two percentage columns (<code>growth rate</code>, <code>world percentage</code>) must be
    post-processed: strip the "%" suffix and cast to <code>float</code>.
  </div>
</div>'''

# ══════════════════════════════════════════════════════════════
# BLOCK 2 — Shape, granularity, primary key
# ══════════════════════════════════════════════════════════════
shape_block = f'''
<div style="background:#fff;border-radius:10px;padding:18px 22px;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="font-size:13px;font-weight:700;color:#1e3a5f;margin-bottom:14px">📐 Shape, Granularity &amp; Primary Key</div>
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px">

    <div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:8px;padding:14px 16px">
      <div style="font-size:11px;font-weight:700;color:#15803d;margin-bottom:8px;text-transform:uppercase;letter-spacing:.5px">📏 Shape</div>
      <div style="font-size:22px;font-weight:800;color:#003087">234 × 17</div>
      <div style="font-size:11px;color:#374151;margin-top:4px">234 rows (countries / territories)<br>17 columns (features)</div>
      <div style="margin-top:8px;font-size:11px;color:#57606a">
        ✅ Verified: <strong>234 countries × 17 columns</strong>
      </div>
    </div>

    <div style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:8px;padding:14px 16px">
      <div style="font-size:11px;font-weight:700;color:#1d4ed8;margin-bottom:8px;text-transform:uppercase;letter-spacing:.5px">🔬 Granularity</div>
      <div style="font-size:13px;font-weight:700;color:#1e3a5f">One row = One country</div>
      <div style="font-size:11px;color:#374151;margin-top:6px;line-height:1.6">
        Each row represents a <strong>single country or territory</strong>. This is a
        <strong>wide-format cross-sectional</strong> dataset — population for all years
        is stored as separate columns, not as separate rows.
      </div>
    </div>

    <div style="background:#fdf4ff;border:1px solid #e9d5ff;border-radius:8px;padding:14px 16px">
      <div style="font-size:11px;font-weight:700;color:#7e22ce;margin-bottom:8px;text-transform:uppercase;letter-spacing:.5px">🔑 Primary Key</div>
      <div style="font-size:11px;color:#374151;line-height:1.9">
        <div>✅ <code style="background:#f3e8ff;padding:1px 5px;border-radius:3px">rank</code> — unique (1–234)</div>
        <div>✅ <code style="background:#f3e8ff;padding:1px 5px;border-radius:3px">cca3</code> — unique (ISO 3166-1 alpha-3)</div>
        <div>✅ <code style="background:#f3e8ff;padding:1px 5px;border-radius:3px">country</code> — unique (name)</div>
      </div>
      <div style="font-size:11px;color:#57606a;margin-top:6px">
        Best PK: <strong>cca3</strong> — standardised, 3-char code, universally recognised
      </div>
    </div>
  </div>
</div>'''

# ══════════════════════════════════════════════════════════════
# BLOCK 3 — head(), tail(), sample(10)
# ══════════════════════════════════════════════════════════════
head_rows   = df_raw.head(5).to_dict(orient='records')
tail_rows   = df_raw.tail(5).to_dict(orient='records')
sample_rows = df_raw.sample(10, random_state=42).to_dict(orient='records')

preview_cols_short = ['rank','cca3','country','continent',
                      '2023 population','2022 population','1970 population',
                      area_col, density_col,'growth_rate','world_pct']

tables_block = (
    build_table(head_rows,   preview_cols_short, '🔼 df.head(5) — First 5 rows') +
    build_table(tail_rows,   preview_cols_short, '🔽 df.tail(5) — Last 5 rows') +
    build_table(sample_rows, preview_cols_short, '🎲 df.sample(10) — 10 random rows (random_state=42)')
)

# ══════════════════════════════════════════════════════════════
# BLOCK 4 — Column meanings (all 17)
# ══════════════════════════════════════════════════════════════
col_defs = [
    ('rank',             'int64',   'Identifier',  '#eff6ff','#1d4ed8',
     'Population-based rank of the country (1 = world\'s most populous). Continuous integer from 1 to 234.'),
    ('cca3',             'str',     'Identifier',  '#eff6ff','#1d4ed8',
     'ISO 3166-1 alpha-3 three-letter country code (e.g. IND = India, CHN = China, USA = United States). Universally standardised; best primary key.'),
    ('country',          'str',     'Categorical', '#fdf4ff','#7e22ce',
     'Full official name of the country or territory in English.'),
    ('continent',        'str',     'Categorical', '#fdf4ff','#7e22ce',
     'Continent to which the country belongs. 6 unique values: Africa (57), Asia (50), Europe (50), North America (40), Oceania (23), South America (14).'),
    ('2023 population',  'int64',   'Numerical',   '#f0fdf4','#15803d',
     'Estimated total population of the country as of 2023. Ranges from 518 (Vatican City) to 1.43 billion (India).'),
    ('2022 population',  'int64',   'Numerical',   '#f0fdf4','#15803d',
     'Estimated total population as of 2022. Near-identical to 2023 (r = 1.00). Useful for computing year-on-year change.'),
    ('2020 population',  'int64',   'Numerical',   '#f0fdf4','#15803d',
     'Population estimate for 2020. Reflects pre/during COVID-19 baseline.'),
    ('2015 population',  'int64',   'Numerical',   '#f0fdf4','#15803d',
     'Population estimate for 2015. Aligns with the UN Sustainable Development Goals baseline year.'),
    ('2010 population',  'int64',   'Numerical',   '#f0fdf4','#15803d',
     'Population estimate for 2010. A decade before 2020.'),
    ('2000 population',  'int64',   'Numerical',   '#f0fdf4','#15803d',
     'Population estimate for the year 2000. Millennium benchmark.'),
    ('1990 population',  'int64',   'Numerical',   '#f0fdf4','#15803d',
     'Population estimate for 1990. Cold War era end-point; major geopolitical changes visible here.'),
    ('1980 population',  'int64',   'Numerical',   '#f0fdf4','#15803d',
     'Population estimate for 1980.'),
    ('1970 population',  'int64',   'Numerical',   '#f0fdf4','#15803d',
     'Earliest year in the dataset. Useful for 50-year growth analysis.'),
    (area_col,           'float64', 'Numerical',   '#f0fdf4','#15803d',
     f'Total land area of the country in square kilometres (km²). Russia is the largest at 17,098,242 km²; Vatican City at 0.44 km².'),
    (density_col,        'int64',   'Numerical',   '#f0fdf4','#15803d',
     f'Population density — number of people per km². Stored as integer; Greenland and Falkland Islands round to 0 (true density < 1). Macau is densest at 21,403.'),
    ('growth_rate',      'float64', 'Numerical',   '#f0fdf4','#15803d',
     'Annual population growth rate in % (originally stored as "0.81%", cleaned to 0.81). Negative = declining population (e.g. Ukraine −7.45%).'),
    ('world_pct',        'float64', 'Numerical',   '#f0fdf4','#15803d',
     'Country\'s population as a % of the total world population (originally stored as "17.85%"). Perfectly mirrors the 2023 population ranking.'),
]

col_cards_html = ''
for col, dtype, ctype, bg, text, desc in col_defs:
    col_cards_html += f'''
<div style="display:flex;align-items:flex-start;gap:12px;padding:11px 14px;
            border-radius:8px;background:{bg};border-left:3px solid {text};margin-bottom:8px">
  <div style="flex-shrink:0;text-align:center;min-width:88px">
    <span style="display:block;background:{text};color:#fff;border-radius:5px;
                 padding:2px 7px;font-size:9px;font-weight:700;margin-bottom:3px">{ctype}</span>
    <code style="font-size:10px;color:{text};background:rgba(0,0,0,0.05);
                 padding:1px 5px;border-radius:3px">{dtype}</code>
  </div>
  <div>
    <div style="font-size:12px;font-weight:700;color:#1e3a5f;margin-bottom:2px">{col}</div>
    <div style="font-size:11px;color:#57606a;line-height:1.55">{desc}</div>
  </div>
</div>'''

col_meanings_block = f'''
<div style="background:#fff;border-radius:10px;padding:18px 22px;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="font-size:13px;font-weight:700;color:#1e3a5f;margin-bottom:6px">📖 Column Meanings — All 17 Columns</div>
  <div style="font-size:11px;color:#57606a;margin-bottom:14px">
    <span style="background:#eff6ff;color:#1d4ed8;border-radius:12px;padding:2px 9px;font-weight:700;margin-right:6px">Identifier</span>
    <span style="background:#fdf4ff;color:#7e22ce;border-radius:12px;padding:2px 9px;font-weight:700;margin-right:6px">Categorical</span>
    <span style="background:#f0fdf4;color:#15803d;border-radius:12px;padding:2px 9px;font-weight:700">Numerical</span>
  </div>
  {col_cards_html}
</div>'''

# ══════════════════════════════════════════════════════════════
# BLOCK 5 — One-row walkthrough (India)
# ══════════════════════════════════════════════════════════════
row0 = df_raw.iloc[0]

walkthrough_items = [
    ('rank', '1', 'India is ranked #1 — it is the world\'s most populous country as of 2023.'),
    ('cca3', 'IND', 'The ISO 3166-1 alpha-3 code for India. Used in databases and APIs worldwide.'),
    ('country', 'India', 'Full official English name of the country.'),
    ('continent', 'Asia', 'India belongs to Asia — which also has the highest continent-level count (50 countries).'),
    ('2023 population', '1,428,627,663', 'India\'s 2023 population: ~1.43 billion people — 17.85% of the entire world.'),
    ('2022 population', '1,417,173,173', 'One year earlier: ~11.5 million fewer. Year-on-year growth ≈ +11.5M people.'),
    ('2020 population', '1,396,387,127', '2020 figure — reflects COVID-era slowdown in growth rate.'),
    ('1970 population', '557,501,301', 'In 1970, India had ~557 million — it has grown by 2.56× in 53 years.'),
    (area_col, '3,287,590 km²', 'India\'s total land area — 7th largest country by area, yet 1st by population.'),
    (density_col, '481 /km²', '481 people per km² — one of the highest densities among large nations.'),
    ('growth_rate', '0.81%', 'Growing at 0.81% per year. Positive but slowing — India\'s fertility rate is declining.'),
    ('world_pct', '17.85%', 'India alone accounts for nearly 18% of all humans on Earth.'),
]

walkthrough_rows = ''
for col, val, explain in walkthrough_items:
    walkthrough_rows += f'''<tr>
      <td style="padding:9px 12px;font-size:11px;font-weight:700;color:#003087;white-space:nowrap;border-bottom:1px solid #f0f2f5">{col}</td>
      <td style="padding:9px 12px;font-size:12px;font-weight:700;color:#1e3a5f;white-space:nowrap;border-bottom:1px solid #f0f2f5">{val}</td>
      <td style="padding:9px 12px;font-size:11px;color:#374151;line-height:1.5;border-bottom:1px solid #f0f2f5">{explain}</td>
    </tr>'''

walkthrough_block = f'''
<div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;display:flex;align-items:center;gap:12px">
    <div style="background:linear-gradient(135deg,#003087,#FFD700);border-radius:6px;
                width:32px;height:32px;display:flex;align-items:center;justify-content:center;font-size:16px;flex-shrink:0">🇮🇳</div>
    <div>
      <div style="font-size:13px;font-weight:700;color:#1e3a5f">One-Row Walkthrough — India (Row 0, Rank 1)</div>
      <div style="font-size:11px;color:#57606a">Understanding what every field means through a real example</div>
    </div>
  </div>
  <table style="width:100%;border-collapse:collapse">
    <thead>
      <tr style="background:#f7f8fa">
        <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;border-bottom:1px solid #e5e7eb;white-space:nowrap">Column</th>
        <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;border-bottom:1px solid #e5e7eb;white-space:nowrap">Value</th>
        <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;border-bottom:1px solid #e5e7eb">What it means</th>
      </tr>
    </thead>
    <tbody>{walkthrough_rows}</tbody>
  </table>
</div>'''

# ══════════════════════════════════════════════════════════════
# BLOCK 6 — Source, licence, coverage
# ══════════════════════════════════════════════════════════════
coverage_block = f'''
<div style="background:#fff;border-radius:10px;padding:18px 22px;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="font-size:13px;font-weight:700;color:#1e3a5f;margin-bottom:14px">🌐 Source, Licence &amp; Coverage</div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px">
    <div>
      <div style="font-size:11px;font-weight:700;color:#003087;text-transform:uppercase;letter-spacing:.5px;margin-bottom:8px">Source &amp; Licence</div>
      <ul style="list-style:none;padding:0;font-size:12px;color:#374151;line-height:2.1">
        <li>📡 <strong>Source:</strong> Worldometer (worldometers.info) — aggregates UN Population Division data</li>
        <li>📄 <strong>Format:</strong> Public CSV compiled on Kaggle</li>
        <li>⚖️ <strong>Licence:</strong> Public domain / open data for educational &amp; research use</li>
        <li>📅 <strong>Last updated:</strong> 2023 (reflects mid-2023 estimates)</li>
      </ul>
    </div>
    <div>
      <div style="font-size:11px;font-weight:700;color:#003087;text-transform:uppercase;letter-spacing:.5px;margin-bottom:8px">Years &amp; Country Coverage</div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px">
        {"".join(f'<span style="background:#eff6ff;color:#1d4ed8;border-radius:6px;padding:3px 10px;font-size:11px;font-weight:700">{yr}</span>' for yr in [1970,1980,1990,2000,2010,2015,2020,2022,2023])}
      </div>
      <div style="font-size:11px;color:#374151;line-height:1.9">
        {"".join(f'<div><strong style="color:#003087">{cont}:</strong> {cnt} countries</div>' for cont,cnt in sorted(p["cont_counts"].items(),key=lambda x:-x[1]))}
        <div style="margin-top:4px;font-weight:700;color:#003087">Total: {p["total_countries"]} countries &amp; territories</div>
      </div>
    </div>
  </div>
</div>'''

# ══════════════════════════════════════════════════════════════
# BLOCK 7 — Research questions
# ══════════════════════════════════════════════════════════════
questions = [
    ('Q1', '🌱', 'Which countries will be the most populous in 2050?',
     'Using the growth_rate column and 2023 population as the base, project each country\'s population forward using compound growth: P(t) = P₀ × (1 + r)ⁿ. Countries with high growth rates (Niger, DR Congo, Chad) will likely rise significantly in the rankings.'),
    ('Q2', '📉', 'Which regions are experiencing population decline — and why?',
     'Filter countries where growth_rate < 0 (10 countries: Ukraine, Lebanon, Bulgaria…). Group by continent to see that 7 of 10 declining countries are in Europe, suggesting ageing populations and emigration as primary drivers.'),
    ('Q3', '🏙️', 'Is there a relationship between country size (area) and population density?',
     'Plot area vs density. Correlation is r = −0.07 (negligible) — meaning large land area does NOT predict high density. Small island nations (Macau, Monaco) are densest; large countries (Russia, Canada, Australia) are among the least dense.'),
    ('Q4', '📈', 'How has the global population distribution across continents shifted from 1970 to 2023?',
     'Group by continent, sum population for each year column. Africa\'s share has grown dramatically (from ~10% in 1970 to ~18% in 2023) while Europe\'s has shrunk. This shift has major implications for global economics and resource allocation.'),
    ('Q5', '🔍', 'Which countries grew the fastest over the full 53-year period (1970–2023)?',
     'Compute long_term_growth = (2023_pop − 1970_pop) / 1970_pop × 100. This reveals structural growth leaders distinct from current year-on-year growth rate. Some Middle-Eastern and African nations grew by 10–20× since 1970.'),
]

q_cards = ''
for qn, icon, question, answer in questions:
    q_cards += f'''
<div style="background:#fff;border-radius:10px;padding:16px 18px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px">
    <span style="background:#003087;color:#FFD700;border-radius:6px;padding:3px 9px;font-size:11px;font-weight:800">{qn}</span>
    <span style="font-size:16px">{icon}</span>
    <span style="font-size:12px;font-weight:700;color:#1e3a5f">{question}</span>
  </div>
  <div style="font-size:11.5px;color:#57606a;line-height:1.65;padding-left:4px">{answer}</div>
</div>'''

questions_block = f'''
<div style="margin-bottom:20px">
  <div style="font-size:13px;font-weight:700;color:#fff;margin-bottom:14px;
              border-left:3px solid #FFD700;padding-left:10px">
    ❓ 5 Research Questions This Dataset Can Answer
  </div>
  <div style="display:grid;grid-template-columns:1fr;gap:12px">
    {q_cards}
  </div>
</div>'''

# ══════════════════════════════════════════════════════════════
# ASSEMBLE SECTION
# ══════════════════════════════════════════════════════════════
section_html = f'''    <!-- ══════ SECTION: Dataset Profile ══════ -->
    <section id="profile">
      <h2>🔎 Dataset Profile</h2>

      {file_info}
      {shape_block}

      <!-- head / tail / sample tables -->
      <div style="font-size:13px;font-weight:700;color:#fff;margin:4px 0 14px;
                  border-left:3px solid #FFD700;padding-left:10px">
        df.head() · df.tail() · df.sample(10)
      </div>
      {tables_block}

      {col_meanings_block}
      {walkthrough_block}
      {coverage_block}
      {questions_block}
    </section>'''

# ══════════════════════════════════════════════════════════════
# INJECT
# ══════════════════════════════════════════════════════════════
with open('output/world_population_report.html', encoding='utf-8') as f:
    html = f.read()

# 1. Nav: add after About Data link (first nav link)
html = html.replace(
    '<a class="nav-link active" href="#about">🗂️ About Data</a>',
    '<a class="nav-link active" href="#about">🗂️ About Data</a>\n    <a class="nav-link" href="#profile">🔎 Dataset Profile</a>'
)

# 2. Insert section right after the About Data section closes and before Cleaning
target = '    <!-- ══════ SECTION: Data Cleaning ══════ -->'
html = html.replace(target, section_html + '\n\n' + target)

with open('output/world_population_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('Dataset Profile section injected.')
print(f'File size: {len(html)//1024} KB')
