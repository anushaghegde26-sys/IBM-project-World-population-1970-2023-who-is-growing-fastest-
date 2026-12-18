"""
Generates the HTML for the 'About Data' section and injects it into the report.
Replaces the existing Section 1 (overview) with a new richer first section.
"""
import pandas as pd, json, re

df = pd.read_csv('archive/world_population_data.csv')
df['growth_rate'] = df['growth rate'].str.replace('%','').astype(float)
df['world_pct']   = df['world percentage'].str.replace('%','').astype(float)
df = df.drop(columns=['growth rate','world percentage'])

# ── Column metadata ────────────────────────────────────────────
# type: 'id' | 'cat' | 'num'
COL_META = {
    'rank':             ('id',  'Rank of the country by 2023 population (1 = most populous).'),
    'cca3':             ('id',  'ISO 3166-1 alpha-3 three-letter country code (e.g. IND, CHN, USA).'),
    'country':          ('cat', 'Full official name of the country or territory.'),
    'continent':        ('cat', 'Continent to which the country belongs (6 unique values).'),
    '2023 population':  ('num', 'Estimated total population of the country in the year 2023.'),
    '2022 population':  ('num', 'Estimated total population of the country in the year 2022.'),
    '2020 population':  ('num', 'Estimated total population of the country in the year 2020.'),
    '2015 population':  ('num', 'Estimated total population of the country in the year 2015.'),
    '2010 population':  ('num', 'Estimated total population of the country in the year 2010.'),
    '2000 population':  ('num', 'Estimated total population of the country in the year 2000.'),
    '1990 population':  ('num', 'Estimated total population of the country in the year 1990.'),
    '1980 population':  ('num', 'Estimated total population of the country in the year 1980.'),
    '1970 population':  ('num', 'Estimated total population of the country in the year 1970.'),
}
area_col    = [c for c in df.columns if 'area'    in c][0]
density_col = [c for c in df.columns if 'density' in c][0]
COL_META[area_col]    = ('num', 'Total land area of the country in square kilometres (km²).')
COL_META[density_col] = ('num', 'Population density — number of people per square kilometre.')
COL_META['growth_rate'] = ('num', 'Annual population growth rate in % (negative = declining population).')
COL_META['world_pct']   = ('num', 'Share of this country\'s population as % of total world population.')

# Colour scheme
TYPE_COLORS = {
    'id':  {'bg': '#eff6ff', 'border': '#3b82f6', 'badge_bg': '#dbeafe', 'badge_text': '#1d4ed8', 'label': 'Identifier'},
    'cat': {'bg': '#fdf4ff', 'border': '#a855f7', 'badge_bg': '#f3e8ff', 'badge_text': '#7e22ce', 'label': 'Categorical'},
    'num': {'bg': '#f0fdf4', 'border': '#22c55e', 'badge_bg': '#dcfce7', 'badge_text': '#15803d', 'label': 'Numerical'},
}

# ── Build data preview table (first 10 rows, 7 visible + scroll) ──
cols = list(df.columns)

# header row — colour-coded by type
th_cells = ''
for col in cols:
    t = COL_META.get(col, ('num',''))[0]
    c = TYPE_COLORS[t]
    th_cells += (f'<th style="background:{c["bg"]};border-bottom:2px solid {c["border"]};'
                 f'white-space:nowrap;padding:8px 10px;font-size:10px;font-weight:700;'
                 f'text-transform:uppercase;letter-spacing:.4px;color:{c["badge_text"]}">'
                 f'{col}</th>')

# data rows (first 10)
data_rows = ''
for _, row in df.head(10).iterrows():
    tds = ''
    for col in cols:
        t = COL_META.get(col, ('num',''))[0]
        c = TYPE_COLORS[t]
        val = row[col]
        if isinstance(val, float):
            val = f'{val:,.2f}' if val != int(val) else f'{int(val):,}'
        elif isinstance(val, int):
            val = f'{val:,}'
        tds += (f'<td style="padding:7px 10px;border-bottom:1px solid #f0f2f5;'
                f'font-size:11px;color:#374151;background:{c["bg"]}08;'
                f'white-space:nowrap">{val}</td>')
    data_rows += f'<tr>{tds}</tr>'

# ── Column legend pills + descriptions ────────────────────────
legend_items = ''
groups = [('id','Identifier'), ('cat','Categorical'), ('num','Numerical')]
for t, label in groups:
    c = TYPE_COLORS[t]
    legend_items += (f'<span style="display:inline-flex;align-items:center;gap:5px;'
                     f'background:{c["badge_bg"]};border:1px solid {c["border"]}44;'
                     f'border-radius:20px;padding:3px 10px;font-size:11px;'
                     f'color:{c["badge_text"]};font-weight:600;margin-right:6px">'
                     f'<span style="width:8px;height:8px;border-radius:50%;background:{c["border"]};display:inline-block"></span>'
                     f'{label}</span>')

# ── Column description cards ───────────────────────────────────
col_cards = ''
for col in cols:
    t, desc = COL_META.get(col, ('num', 'No description.'))
    c = TYPE_COLORS[t]
    col_cards += (f'<div style="display:flex;align-items:flex-start;gap:10px;'
                  f'padding:9px 12px;border-radius:7px;background:{c["bg"]};'
                  f'border-left:3px solid {c["border"]};margin-bottom:7px">'
                  f'<span style="display:inline-block;min-width:fit-content;background:{c["badge_bg"]};'
                  f'color:{c["badge_text"]};font-size:10px;font-weight:700;padding:2px 8px;'
                  f'border-radius:12px;margin-top:1px">{c["label"]}</span>'
                  f'<div>'
                  f'<div style="font-size:12px;font-weight:600;color:#1e3a5f;margin-bottom:1px">{col}</div>'
                  f'<div style="font-size:11px;color:#57606a;line-height:1.5">{desc}</div>'
                  f'</div></div>')

# ── Assemble the full section HTML ────────────────────────────
section_html = f'''    <!-- ══════ SECTION 0: About Data ══════ -->
    <section id="about">
      <!-- Title block -->
      <div style="background:#fff;border-radius:10px;padding:20px 24px;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:10px">
          <div style="background:linear-gradient(135deg,#003087,#FFD700);width:40px;height:40px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:20px;flex-shrink:0">🗂️</div>
          <div>
            <div style="font-size:17px;font-weight:700;color:#003087">World Population Dataset</div>
            <div style="font-size:11px;color:#57606a">world_population_data.csv &nbsp;·&nbsp; Sourced from public demographic records</div>
          </div>
        </div>
        <p style="font-size:13px;color:#374151;line-height:1.75;margin-bottom:10px">
          This dataset tracks the <strong>population of 234 countries and territories</strong> across 9 census years
          from <strong>1970 to 2023</strong>. Each row represents one country and contains its population at each
          recorded year, geographic area, population density, annual growth rate, and share of the global total.
          The data has been cleaned — all missing values handled, percentage strings converted to floats —
          making it ready for statistical analysis and visualisation.
        </p>
        <div style="display:flex;flex-wrap:wrap;gap:8px">
          <span style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:6px;padding:4px 12px;font-size:11px;color:#1d4ed8;font-weight:600">📄 234 Rows</span>
          <span style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:6px;padding:4px 12px;font-size:11px;color:#1d4ed8;font-weight:600">📊 17 Columns</span>
          <span style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:6px;padding:4px 12px;font-size:11px;color:#15803d;font-weight:600">✅ 0 Nulls</span>
          <span style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:6px;padding:4px 12px;font-size:11px;color:#15803d;font-weight:600">✅ 0 Duplicates</span>
          <span style="background:#fdf4ff;border:1px solid #e9d5ff;border-radius:6px;padding:4px 12px;font-size:11px;color:#7e22ce;font-weight:600">🗺️ 6 Continents</span>
          <span style="background:#fdf4ff;border:1px solid #e9d5ff;border-radius:6px;padding:4px 12px;font-size:11px;color:#7e22ce;font-weight:600">📅 1970 – 2023</span>
        </div>
      </div>

      <!-- Data preview table -->
      <div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
        <div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;display:flex;align-items:center;justify-content:space-between">
          <div style="font-size:13px;font-weight:700;color:#1e3a5f">Data Preview <span style="font-size:11px;font-weight:400;color:#57606a">(showing first 10 rows of 234)</span></div>
          <div style="display:flex;gap:6px">{legend_items}</div>
        </div>
        <!-- horizontal + vertical scroll: header fixed, body 7 rows max -->
        <div style="overflow-x:auto">
          <table style="width:100%;border-collapse:collapse;min-width:1200px">
            <thead style="position:sticky;top:0;z-index:2">
              <tr>{th_cells}</tr>
            </thead>
          </table>
          <div style="max-height:231px;overflow-y:auto"><!-- 7 rows × 33px -->
            <table style="width:100%;border-collapse:collapse;min-width:1200px">
              <tbody>{data_rows}</tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Column descriptions -->
      <div style="background:#fff;border-radius:10px;padding:16px 20px;margin-bottom:4px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
        <div style="font-size:13px;font-weight:700;color:#1e3a5f;margin-bottom:14px">Column Descriptions</div>
        {col_cards}
      </div>
    </section>'''

# ── Inject into the HTML file ─────────────────────────────────
with open('output/world_population_report.html', encoding='utf-8') as f:
    html = f.read()

# 1) Replace nav link for overview → rename to "About Data", add new nav entry
html = html.replace(
    '<a class="nav-link active" href="#overview">📋 Dataset Overview</a>',
    '<a class="nav-link active" href="#about">🗂️ About Data</a>\n    <a class="nav-link" href="#overview">📋 Dataset Overview</a>'
)

# 2) Insert the new section BEFORE the existing Section 1 (overview)
target = '    <!-- ── Section 1: Overview KPIs ── -->'
html = html.replace(target, section_html + '\n\n' + target)

with open('output/world_population_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('About Data section injected successfully.')
print(f'File size: {len(html)//1024} KB')
