"""
Builds and injects the Feature Engineering section into the HTML report.
"""
import json, base64, io
import pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

with open('output/feature_eng_summary.json') as f:
    s = json.load(f)

def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()

def fmt_v(v):
    try: v = float(v)
    except: return str(v)
    if abs(v) >= 1e9: return '%.2fB' % (v/1e9)
    if abs(v) >= 1e6: return '%.1fM' % (v/1e6)
    if abs(v) >= 1e3: return '{:,.0f}'.format(v)
    return '%.2f' % v

# ═══════════════════════════════════════════════════════════════
# CHARTS
# ═══════════════════════════════════════════════════════════════

# Chart 1: Pop tier distribution (donut)
pop_tiers = {str(k):v for k,v in s['bins']['pop_tier'].items()}
fig, ax = plt.subplots(figsize=(5,5))
colors = ['#93c5fd','#60a5fa','#3b82f6','#1d4ed8','#1e3a8a','#0f172a']
wedges, texts, autotexts = ax.pie(
    list(pop_tiers.values()), labels=list(pop_tiers.keys()),
    autopct='%1.0f%%', startangle=140,
    colors=colors, pctdistance=0.75,
    wedgeprops=dict(width=0.52))
for t in texts: t.set_fontsize(8)
for at in autotexts: at.set_fontsize(7); at.set_color('white')
ax.set_title('Population Size Tiers', fontsize=10, fontweight='bold', color='#1e3a5f')
plt.tight_layout()
chart_pop_tier_b64 = fig_to_b64(fig)
plt.close(fig)

# Chart 2: Growth tier × continent (stacked bar)
gt_cont = pd.DataFrame(s['growth_tier_cont'])
# convert growth_tier to str (may be categorical)
gt_cont['growth_tier'] = gt_cont['growth_tier'].astype(str)
pivot = gt_cont.pivot(index='continent', columns='growth_tier', values='count').fillna(0)
tier_order = ['Declining (<-1%)', 'Shrinking (-1–0%)', 'Slow (0–1%)', 'Moderate (1–2%)', 'Fast (>2%)']
# only keep cols that exist
tier_order = [t for t in tier_order if t in pivot.columns]
# also include any columns not in our expected order
extra = [c for c in pivot.columns if c not in tier_order]
pivot = pivot[tier_order + extra]
fig, ax = plt.subplots(figsize=(9, 4))
tier_colors = ['#dc2626','#f97316','#3b82f6','#22c55e','#15803d']
pivot.plot(kind='bar', stacked=True, ax=ax, color=tier_colors[:len(pivot.columns)], edgecolor='white', linewidth=0.4)
ax.set_xlabel('')
ax.set_ylabel('Number of Countries')
ax.set_title('Growth Rate Tiers by Continent', fontsize=10, fontweight='bold', color='#1e3a5f')
ax.tick_params(axis='x', rotation=30, labelsize=8)
ax.legend(fontsize=7, loc='upper right')
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
chart_growth_tier_b64 = fig_to_b64(fig)
plt.close(fig)

# Chart 3: Continent yearly population (line, stacked area)
yc = pd.DataFrame(s['yearly_cont'])
continents = yc['continent'].unique()
cont_colors = {'Africa':'#f97316','Asia':'#3b82f6','Europe':'#8b5cf6',
               'North America':'#10b981','Oceania':'#f43f5e','South America':'#eab308'}
fig, ax = plt.subplots(figsize=(9,4))
for cont in continents:
    sub = yc[yc['continent']==cont].sort_values('year')
    ax.plot(sub['year'], sub['population']/1e9,
            marker='o', markersize=4, linewidth=2,
            color=cont_colors.get(cont,'#888'), label=cont)
ax.set_xlabel('Year', fontsize=9)
ax.set_ylabel('Population (Billions)', fontsize=9)
ax.set_title('Yearly Population by Continent (1970–2023)', fontsize=10, fontweight='bold', color='#1e3a5f')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: '%.1fB'%x))
ax.legend(fontsize=8)
ax.spines[['top','right']].set_visible(False)
ax.grid(alpha=0.2)
plt.tight_layout()
chart_cont_trend_b64 = fig_to_b64(fig)
plt.close(fig)

# Chart 4: Top 10 countries 53-year growth
top10 = pd.DataFrame(s['top10_53yr'])
fig, ax = plt.subplots(figsize=(9,4))
colors4 = sns.color_palette('YlOrRd', 10)[::-1]
ax.barh(top10['country'][::-1], top10['pop_growth_pct'][::-1], color=colors4)
ax.set_xlabel('53-Year Growth (%)')
ax.set_title('Top 10 Countries by 53-Year Population Growth (1970→2023)', fontsize=10, fontweight='bold', color='#1e3a5f')
for i,(val,country) in enumerate(zip(top10['pop_growth_pct'][::-1], top10['country'][::-1])):
    ax.text(val+10, i, '%.0f%%'%val, va='center', fontsize=8)
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
chart_top10_growth_b64 = fig_to_b64(fig)
plt.close(fig)

# Chart 5: Pivot — continent share over years
pivot_data = s['pivot_cont_year']
years = sorted([int(y) for y in list(pivot_data.values())[0].keys()])
conts = list(pivot_data.keys())
fig, ax = plt.subplots(figsize=(9,4))
bottom = np.zeros(len(years))
for cont in conts:
    vals = np.array([pivot_data[cont][str(y)]/1e9 for y in years])
    ax.bar([str(y) for y in years], vals, bottom=bottom,
           color=cont_colors.get(cont,'#888'), label=cont, edgecolor='white', linewidth=0.3)
    bottom += vals
ax.set_xlabel('Year', fontsize=9)
ax.set_ylabel('Population (Billions)', fontsize=9)
ax.set_title('World Population by Continent — Stacked (1970–2023)', fontsize=10, fontweight='bold', color='#1e3a5f')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: '%.1fB'%x))
ax.legend(fontsize=7, loc='upper left')
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()
chart_pivot_b64 = fig_to_b64(fig)
plt.close(fig)

print('Charts done.')

# ═══════════════════════════════════════════════════════════════
# BUILD HTML BLOCKS
# ═══════════════════════════════════════════════════════════════

def card(label, value, sub='', border='#3b82f6'):
    return f'''<div style="background:#fff;border-radius:10px;padding:14px 16px;
              box-shadow:0 2px 8px rgba(0,0,0,.1);border-top:3px solid {border}">
      <div style="font-size:10px;color:#57606a;text-transform:uppercase;letter-spacing:.5px;margin-bottom:3px">{label}</div>
      <div style="font-size:18px;font-weight:800;color:#1e3a5f">{value}</div>
      {'<div style="font-size:10px;color:#57606a;margin-top:2px">%s</div>' % sub if sub else ''}
    </div>'''

def th(label, align='left'):
    return f'<th style="padding:8px 10px;font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:.4px;color:#57606a;border-bottom:1px solid #e5e7eb;white-space:nowrap;text-align:{align}">{label}</th>'

def td(val, bold=False, color='#374151', align='left'):
    fw = '700' if bold else '400'
    return f'<td style="padding:7px 10px;font-size:11px;font-weight:{fw};color:{color};border-bottom:1px solid #f0f2f5;text-align:{align};white-space:nowrap">{val}</td>'

# ── A) Derived columns table ──────────────────────────────────
derived_defs = [
    ('pop_growth_abs',    'int64',   'people',   'Absolute population increase from 1970 to 2023 (2023_pop − 1970_pop)'),
    ('pop_growth_pct',    'float64', '%',        '53-year percentage growth: ((2023−1970)/1970)×100. UAE tops at +3,093%'),
    ('pop_change_1yr',    'int64',   'people',   'Single-year change: 2023_pop − 2022_pop. Negative = shrinking in 2023'),
    ('density_exact',     'float64', '/km²',     'Exact float density: 2023_pop / area_km2 (vs integer density in raw data)'),
    ('log_pop_2023',      'float64', 'log10',    'Log-10 of 2023 population — compresses extreme range for visualisation'),
    ('world_share_pct',   'float64', '%',        'Recalculated world share from scratch (sums to 100.00%)'),
    ('decade_growth_pct', 'float64', '%',        '10-year growth: ((2020_pop − 2010_pop)/2010_pop)×100'),
]

derived_rows = ''
for col, dtype, unit, desc in derived_defs:
    derived_rows += f'<tr>{"".join([td(col,bold=True,color="#003087"), td(dtype), td(unit), td(desc)])}</tr>'

derived_block = f'''
<div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;color:#1e3a5f">
    🧮 Derived Columns — 7 new features created
  </div>
  <table style="width:100%;border-collapse:collapse">
    <thead><tr style="background:#f7f8fa">
      {th('Column')}{th('dtype')}{th('Unit')}{th('Description')}
    </tr></thead>
    <tbody>{derived_rows}</tbody>
  </table>
</div>'''

# ── B) Bins block ──────────────────────────────────────────────
bin_defs = [
    ('pop_tier',         'Population Size Tier', '#3b82f6',
     [('Micro (<1M)',74),('Small (1–10M)',65),('Medium (10–50M)',66),('Large (50–100M)',14),('Very Large (100–500M)',13),('Giant (>500M)',2)]),
    ('density_tier',     'Density Tier', '#8b5cf6',
     [('Very Sparse (<10)',19),('Sparse (10–50)',53),('Moderate (50–150)',78),('Dense (150–500)',56),('Very Dense (>500)',28)]),
    ('growth_tier',      'Growth Rate Tier', '#10b981',
     [('Declining (<-1%)',6),('Shrinking (-1–0%)',33),('Slow (0–1%)',96),('Moderate (1–2%)',54),('Fast (>2%)',45)]),
    ('growth53_quartile','53-Year Growth Quartile', '#f97316',
     [('Q1 Lowest',58),('Q2 Low-Mid',59),('Q3 High-Mid',59),('Q4 Highest',58)]),
]

bin_cards = ''
for col, label, color, items in bin_defs:
    rows_b = ''
    for name, cnt in items:
        pct = cnt/234*100
        rows_b += f'''<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px">
          <span style="font-size:11px;color:#374151;font-weight:500">{name}</span>
          <div style="display:flex;align-items:center;gap:8px">
            <div style="width:80px;background:#f0f0f0;border-radius:3px;height:6px">
              <div style="width:{pct:.0f}%;background:{color};height:100%;border-radius:3px"></div>
            </div>
            <span style="font-size:10px;color:#57606a;min-width:28px;text-align:right">{cnt}</span>
          </div>
        </div>'''
    bin_cards += f'''<div style="background:#fff;border-radius:10px;padding:14px 16px;box-shadow:0 2px 8px rgba(0,0,0,.1);border-top:3px solid {color}">
      <div style="font-size:11px;font-weight:700;color:#1e3a5f;margin-bottom:10px">
        <code style="background:#f1f5f9;padding:2px 7px;border-radius:4px;font-size:10px;color:{color}">{col}</code>
        <span style="margin-left:6px">{label}</span>
      </div>
      {rows_b}
    </div>'''

bins_block = f'''
<div style="margin-bottom:24px">
  <div style="font-size:13px;font-weight:700;color:#fff;margin-bottom:14px;border-left:3px solid #FFD700;padding-left:10px">📦 Numeric Bins — 4 binning columns created</div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">
    {bin_cards}
  </div>
</div>'''

# ── C) Groupby summary table ───────────────────────────────────
grp_rows = ''
cont_colors_map = {'Africa':'#f97316','Asia':'#3b82f6','Europe':'#8b5cf6',
                   'North America':'#10b981','Oceania':'#f43f5e','South America':'#eab308'}
for r in s['cont_grp']:
    cont = r['continent']
    col  = cont_colors_map.get(cont,'#888')
    gr_col = '#16a34a' if r['mean_growth_rate']>1 else '#f97316' if r['mean_growth_rate']>0 else '#dc2626'
    grp_rows += f'''<tr>
      <td style="padding:8px 10px;font-size:12px;font-weight:700;border-bottom:1px solid #f0f2f5">
        <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:{col};margin-right:5px"></span>{cont}
      </td>
      {td(str(int(r['countries'])), align='center')}
      {td(fmt_v(r['total_pop_2023']), bold=True, align='right')}
      {td(fmt_v(r['mean_pop_2023']), align='right')}
      {td(fmt_v(r['median_pop_2023']), align='right')}
      {td('%.2f%%'%r['mean_growth_rate'], bold=True, color=gr_col, align='right')}
      {td('%.2f%%'%r['median_growth'], align='right')}
      {td(fmt_v(r['total_area_km2']), align='right')}
      {td(fmt_v(r['total_growth_abs']), align='right')}
    </tr>'''

groupby_block = f'''
<div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;color:#1e3a5f">
    📊 GroupBy — Continent Aggregations (count · mean · median · sum)
  </div>
  <div style="overflow-x:auto">
  <table style="width:100%;border-collapse:collapse;min-width:900px">
    <thead><tr style="background:#f7f8fa">
      {th('Continent')}{th('Countries','center')}{th('Total Pop 2023','right')}{th('Mean Pop','right')}
      {th('Median Pop','right')}{th('Mean Growth','right')}{th('Median Growth','right')}
      {th('Total Area km²','right')}{th('Total Pop Growth (53yr)','right')}
    </tr></thead>
    <tbody>{grp_rows}</tbody>
  </table>
  </div>
</div>'''

# ── D) Pivot table ─────────────────────────────────────────────
pivot_data = s['pivot_cont_year']
years = sorted([int(y) for y in list(pivot_data.values())[0].keys()])
pivot_header = ''.join([th('Continent')] + [th(str(y),'right') for y in years])
pivot_rows_html = ''
for cont in sorted(pivot_data.keys()):
    col = cont_colors_map.get(cont,'#888')
    cells = td(f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:{col};margin-right:5px"></span>{cont}', bold=True)
    for y in years:
        v = pivot_data[cont][str(y)]
        cells += td(fmt_v(v), align='right')
    pivot_rows_html += f'<tr>{cells}</tr>'

# totals row
total_cells = td('<strong>WORLD TOTAL</strong>', bold=True)
for y in years:
    total = sum(pivot_data[c][str(y)] for c in pivot_data)
    total_cells += td(fmt_v(total), bold=True, color='#003087', align='right')
pivot_rows_html += f'<tr style="background:#eff6ff">{total_cells}</tr>'

pivot_block = f'''
<div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;color:#1e3a5f">
    📐 Pivot Table — Continent × Year (Sum of Population)
  </div>
  <div style="overflow-x:auto">
  <table style="width:100%;border-collapse:collapse;min-width:900px">
    <thead><tr style="background:#f7f8fa">{pivot_header}</tr></thead>
    <tbody>{pivot_rows_html}</tbody>
  </table>
  </div>
</div>'''

# ── E) Top/Bottom ranking tables ──────────────────────────────
def ranking_table(title, rows_data, cols_def):
    header = ''.join(th(c[0], c[1]) for c in cols_def)
    rows_html = ''
    for i, r in enumerate(rows_data):
        rank_badge = f'<span style="background:#003087;color:#FFD700;border-radius:4px;padding:1px 7px;font-size:10px;font-weight:800">#{i+1}</span>'
        cells = f'<td style="padding:7px 10px;border-bottom:1px solid #f0f2f5">{rank_badge}</td>'
        for c in cols_def[1:]:
            val = r.get(c[2], '')
            if isinstance(val, float): val = '%.2f' % val
            elif isinstance(val, int): val = '{:,}'.format(val)
            color = c[3] if len(c) > 3 else '#374151'
            bold  = c[4] if len(c) > 4 else False
            cells += td(str(val), bold=bool(bold), color=str(color), align=c[1])
        rows_html += f'<tr>{cells}</tr>'
    return f'''
<div style="background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="padding:10px 14px;border-bottom:1px solid #e5e7eb;font-size:12px;font-weight:700;color:#1e3a5f">{title}</div>
  <table style="width:100%;border-collapse:collapse">
    <thead><tr style="background:#f7f8fa"><th style="padding:8px 10px;font-size:9px;text-transform:uppercase;color:#57606a;border-bottom:1px solid #e5e7eb">#</th>{header}</tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>'''

rankings_block = f'''
<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:24px">
  {ranking_table("🚀 Top 10 — 53-Year Growth (1970→2023)", s['top10_53yr'], [
      ('Country','left','country','#1e3a5f',True),
      ('Continent','left','continent'),
      ('1970 Pop','right','1970 population'),
      ('2023 Pop','right','2023 population'),
      ('Growth %','right','pop_growth_pct','#16a34a',True),
  ])}
  {ranking_table("📉 Bottom 10 — Largest Decline (1970→2023)", s['bottom10_growth'], [
      ('Country','left','country','#1e3a5f',True),
      ('Continent','left','continent'),
      ('Growth %','right','pop_growth_pct','#dc2626',True),
      ('1-yr Change','right','pop_change_1yr'),
  ])}
</div>
<div style="margin-bottom:24px">
  {ranking_table("🏙️ Top 10 — Population Density Ranking", s['top10_density'], [
      ('Country','left','country','#1e3a5f',True),
      ('Continent','left','continent'),
      ('Density /km²','right','density_km2','#8b5cf6',True),
  ])}
</div>'''

# ── F) Join block ──────────────────────────────────────────────
join_rows = ''
for i,r in enumerate(s['enriched_sample'][:10]):
    bg = '#fafafa' if i%2 else '#fff'
    join_rows += f'''<tr style="background:{bg}">
      {td(r["country"],bold=True,color="#003087")}
      {td(r["continent"])}
      {td(r["un_region"])}
      <td style="padding:7px 10px;font-size:11px;border-bottom:1px solid #f0f2f5">
        <span style="background:{"#dcfce7" if r["dev_status"]=="Developed" else "#fef9c3" if r["dev_status"]=="Mixed" else "#fee2e2"};
                     color:{"#15803d" if r["dev_status"]=="Developed" else "#854d0e" if r["dev_status"]=="Mixed" else "#b91c1c"};
                     border-radius:10px;padding:2px 8px;font-size:10px;font-weight:700">{r["dev_status"]}</span>
      </td>
      {td(fmt_v(r["2023 population"]),align='right')}
      {td('%.2f%%'%r["pop_growth_pct"],bold=True,color='#16a34a' if r["pop_growth_pct"]>0 else '#dc2626',align='right')}
    </tr>'''

join_block = f'''
<div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;color:#1e3a5f">
    🔗 Join — Enriched with Continent Metadata
    <span style="font-size:11px;font-weight:400;color:#57606a;margin-left:8px">LEFT JOIN on continent → added un_region, dev_status, area_km2_cont</span>
  </div>
  <div style="overflow-x:auto">
  <table style="width:100%;border-collapse:collapse;min-width:700px">
    <thead><tr style="background:#f7f8fa">
      {th('Country')}{th('Continent')}{th('UN Region')}{th('Dev Status')}{th('2023 Pop','right')}{th('53-yr Growth','right')}
    </tr></thead>
    <tbody>{join_rows}</tbody>
  </table>
  </div>
</div>'''

# ── G) Parquet block ───────────────────────────────────────────
parquet_block = f'''
<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:24px">
  <div style="background:#fff;border-radius:10px;padding:16px 20px;box-shadow:0 2px 8px rgba(0,0,0,.1);border-top:3px solid #3b82f6">
    <div style="font-size:11px;font-weight:700;color:#1d4ed8;text-transform:uppercase;letter-spacing:.5px;margin-bottom:8px">📦 Wide Format — Final Dataset</div>
    <div style="font-family:monospace;font-size:11px;color:#374151;line-height:2;background:#f7f8fa;padding:10px;border-radius:6px">
      File: world_population_final.parquet<br>
      Rows: <strong>{s["parquet_wide"]["rows"]:,}</strong> countries<br>
      Cols: <strong>{s["parquet_wide"]["cols"]}</strong> (orig 17 + 10 new + 7 derived)<br>
      Engine: pyarrow<br>
      Compression: snappy (default)
    </div>
    <div style="font-size:11px;color:#57606a;margin-top:8px">New columns: pop_growth_abs, pop_growth_pct, pop_change_1yr, density_exact, log_pop_2023, world_share_pct, decade_growth_pct, pop_tier, density_tier, growth_tier, growth53_quartile, density_rank, pop_rank_within_cont, growth53_rank + join columns</div>
  </div>
  <div style="background:#fff;border-radius:10px;padding:16px 20px;box-shadow:0 2px 8px rgba(0,0,0,.1);border-top:3px solid #10b981">
    <div style="font-size:11px;font-weight:700;color:#15803d;text-transform:uppercase;letter-spacing:.5px;margin-bottom:8px">📦 Long Format — Melted Dataset</div>
    <div style="font-family:monospace;font-size:11px;color:#374151;line-height:2;background:#f7f8fa;padding:10px;border-radius:6px">
      File: world_population_long.parquet<br>
      Rows: <strong>{s["parquet_long"]["rows"]:,}</strong> (234 countries × 9 years)<br>
      Cols: <strong>{s["parquet_long"]["cols"]}</strong><br>
      Key cols: year (int), population (int)<br>
      Engine: pyarrow
    </div>
    <div style="font-size:11px;color:#57606a;margin-top:8px">Ideal for time-series queries, annual continent totals, and line chart generation. Load with: pd.read_parquet('world_population_long.parquet')</div>
  </div>
</div>'''

# ── Charts grid ────────────────────────────────────────────────
charts_grid = f'''
<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:24px">
  <div style="background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.1)">
    <div style="padding:8px 14px;border-bottom:1px solid #f0f2f5;font-size:10px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.4px">Population Size Tiers</div>
    <img src="data:image/png;base64,{chart_pop_tier_b64}" style="width:100%;display:block">
  </div>
  <div style="background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.1)">
    <div style="padding:8px 14px;border-bottom:1px solid #f0f2f5;font-size:10px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.4px">Growth Tier by Continent</div>
    <img src="data:image/png;base64,{chart_growth_tier_b64}" style="width:100%;display:block">
  </div>
</div>
<div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="padding:8px 14px;border-bottom:1px solid #f0f2f5;font-size:10px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.4px">Yearly Population by Continent (Pivot Line)</div>
  <img src="data:image/png;base64,{chart_cont_trend_b64}" style="width:100%;display:block">
</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:24px">
  <div style="background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.1)">
    <div style="padding:8px 14px;border-bottom:1px solid #f0f2f5;font-size:10px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.4px">Top 10 — 53-Year Growth %</div>
    <img src="data:image/png;base64,{chart_top10_growth_b64}" style="width:100%;display:block">
  </div>
  <div style="background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.1)">
    <div style="padding:8px 14px;border-bottom:1px solid #f0f2f5;font-size:10px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.4px">Stacked Population by Continent × Year</div>
    <img src="data:image/png;base64,{chart_pivot_b64}" style="width:100%;display:block">
  </div>
</div>'''

# ── Assemble section ──────────────────────────────────────────
section_html = f'''    <!-- ══════ SECTION: Feature Engineering ══════ -->
    <section id="features">
      <h2>⚙️ Feature Engineering &amp; Transformation</h2>
      <div style="background:#fff;border-radius:10px;padding:14px 20px;margin-bottom:20px;
                  box-shadow:0 2px 8px rgba(0,0,0,.1);font-size:13px;color:#374151;line-height:1.75">
        Full feature engineering pipeline: <strong>7 derived columns</strong>, <strong>4 binning columns</strong>,
        <strong>continent groupby aggregations</strong> (count, mean, median, sum),
        <strong>pivot tables</strong> (continent × year), <strong>density &amp; growth rankings</strong>,
        a <strong>LEFT JOIN</strong> with continent metadata, and the final datasets exported
        as <strong>Parquet</strong> files in both wide and long format.
      </div>
      {derived_block}
      {bins_block}
      {groupby_block}
      {pivot_block}
      {charts_grid}
      {rankings_block}
      {join_block}
      {parquet_block}
    </section>'''

# ── Inject ─────────────────────────────────────────────────────
with open('output/world_population_report.html', encoding='utf-8') as f:
    html = f.read()

html = html.replace(
    '<a class="nav-link" href="#deepprofile">🧬 Deep Profile</a>',
    '<a class="nav-link" href="#features">⚙️ Feature Eng.</a>\n    <a class="nav-link" href="#deepprofile">🧬 Deep Profile</a>'
)

target = '    <!-- ══════ SECTION: Deep Profile ══════ -->'
html = html.replace(target, section_html + '\n\n' + target)

with open('output/world_population_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('Feature Engineering section injected.')
print('File size: %d KB' % (len(html)//1024))
