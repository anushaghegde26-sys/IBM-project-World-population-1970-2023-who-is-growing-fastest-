"""
Build the 3-panel HTML results page.
Left (20%): sticky navigation
Center (60%): all content sections
Right (20%): summary stats / controls
"""
import json

with open('output/analysis.json') as f:
    d = json.load(f)

meta   = d['meta']
stats  = d['stats']
top10  = d['top10']
fast   = d['fastest_grow']
slow   = d['slowest_grow']
dense  = d['densest']
cont_p = d['continent_pop']
cont_g = d['cont_growth']
charts = d['charts']

def fmt_num(n):
    if n >= 1e9: return f"{n/1e9:.2f}B"
    if n >= 1e6: return f"{n/1e6:.1f}M"
    if n >= 1e3: return f"{n/1e3:.1f}K"
    return str(int(n))

def img(key, style="width:100%;border-radius:6px;"):
    return f'<img src="data:image/png;base64,{charts[key]}" style="{style}">'

# ── TOP 10 TABLE rows ──────────────────────────────────────────
top10_rows = ''
for r in top10:
    cls = 'pos' if r['growth_rate'] > 0 else 'neg'
    sign = '+' if r['growth_rate'] > 0 else ''
    top10_rows += f'''<tr>
      <td>{r["country"]}</td><td>{r["continent"]}</td>
      <td>{fmt_num(r["2023 population"])}</td>
      <td>{r["world_pct"]:.2f}%</td>
      <td class="{cls}">{sign}{r["growth_rate"]:.2f}%</td>
    </tr>'''

# ── FASTEST GROWTH rows ────────────────────────────────────────
fast_rows = ''
for r in fast:
    fast_rows += f'<tr><td>{r["country"]}</td><td>{r["continent"]}</td><td class="pos">+{r["growth_rate"]:.2f}%</td></tr>'

# ── SLOWEST GROWTH rows ────────────────────────────────────────
slow_rows = ''
for r in slow:
    slow_rows += f'<tr><td>{r["country"]}</td><td>{r["continent"]}</td><td class="neg">{r["growth_rate"]:.2f}%</td></tr>'

# ── DENSITY rows ───────────────────────────────────────────────
dense_rows = ''
for r in dense:
    dc = [v for k,v in r.items() if 'density' in k][0]
    dense_rows += f'<tr><td>{r["country"]}</td><td>{r["continent"]}</td><td>{dc:,}/km²</td></tr>'

# ── CONTINENT POPULATION mini bars (right panel) ───────────────
total_pop = sum(cont_p.values())
cont_bars = ''
colors = {'Asia':'#FFD700','Africa':'#f97316','Europe':'#60a5fa',
          'North America':'#34d399','South America':'#a78bfa','Oceania':'#f472b6'}
for cont, pop in sorted(cont_p.items(), key=lambda x: -x[1]):
    pct = pop / total_pop * 100
    col = colors.get(cont, '#888')
    cont_bars += f'''
    <div style="margin-bottom:10px">
      <div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:3px">
        <span style="color:#e2e8f0;font-weight:600">{cont}</span>
        <span style="color:#FFD700;font-weight:700">{pct:.1f}%</span>
      </div>
      <div style="background:rgba(255,255,255,0.12);border-radius:4px;height:8px;overflow:hidden">
        <div style="width:{pct:.1f}%;background:{col};height:100%;border-radius:4px"></div>
      </div>
      <div style="font-size:10px;color:#94a3b8;margin-top:2px">{fmt_num(pop)}</div>
    </div>'''

# ── KEY FACTS for right panel ──────────────────────────────────
key_facts = [
    ("🌍", "Total World Pop", "8.04B"),
    ("🥇", "Most Populous", "India 1.43B"),
    ("📈", "Fastest Growth", "Syria +4.98%"),
    ("📉", "Fastest Decline", "Ukraine −7.45%"),
    ("🏙️", "Densest Place", "Macau 21,403/km²"),
    ("🌱", "Avg Growth", f"{stats['growth_rate']['mean']:.2f}%"),
    ("📊", "Countries", "234"),
    ("🗺️", "Continents", "6"),
]
facts_html = ''
for icon, label, val in key_facts:
    facts_html += f'''<div style="background:rgba(255,255,255,0.08);border:1px solid rgba(255,215,0,0.25);border-radius:8px;padding:10px 12px;margin-bottom:8px">
      <div style="font-size:18px;margin-bottom:2px">{icon}</div>
      <div style="font-size:10px;color:#94a3b8;text-transform:uppercase;letter-spacing:.5px">{label}</div>
      <div style="font-size:14px;font-weight:700;color:#FFD700">{val}</div>
    </div>'''

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>World Population Analysis — St. Aloysius University</title>
<style>
/* ── Reset ── */
*{{box-sizing:border-box;margin:0;padding:0}}

/* ── Full-page gradient bg ── */
html,body{{
  height:100%;
  font-family:-apple-system,"Segoe UI",system-ui,sans-serif;
  font-size:14px;line-height:1.6;
  background:linear-gradient(160deg,#001a4d 0%,#003087 45%,#7a5c00 80%,#FFD700 100%);
  background-attachment:fixed;
  color:#1f2328;
}}

/* ── 3-column shell ── */
.shell{{
  display:flex;
  min-height:100vh;
  align-items:flex-start;
}}

/* ── LEFT PANEL ── */
.left-panel{{
  width:20%;
  min-width:160px;
  position:sticky;
  top:0;
  height:100vh;
  overflow-y:auto;
  background:rgba(0,20,60,0.75);
  backdrop-filter:blur(8px);
  border-right:1px solid rgba(255,215,0,0.2);
  padding:20px 12px;
  flex-shrink:0;
}}
.left-panel::-webkit-scrollbar{{width:4px}}
.left-panel::-webkit-scrollbar-thumb{{background:rgba(255,215,0,0.3);border-radius:2px}}

.brand{{margin-bottom:24px;text-align:center}}
.brand-name{{font-size:12px;font-weight:700;color:#FFD700;text-transform:uppercase;letter-spacing:1px;line-height:1.3}}
.brand-sub{{font-size:10px;color:#94a3b8;margin-top:3px}}

.nav-label{{font-size:9px;font-weight:700;color:#94a3b8;text-transform:uppercase;letter-spacing:1.2px;margin:18px 0 6px 4px}}
.nav-link{{
  display:block;padding:7px 10px;border-radius:6px;
  color:#c8d8f0;font-size:12px;font-weight:500;
  text-decoration:none;margin-bottom:2px;
  border-left:3px solid transparent;
  transition:background .15s,border-color .15s,color .15s;
}}
.nav-link:hover{{background:rgba(255,215,0,0.12);border-left-color:#FFD700;color:#fff}}
.nav-link.active{{background:rgba(255,215,0,0.18);border-left-color:#FFD700;color:#FFD700;font-weight:600}}

.nav-divider{{border:none;border-top:1px solid rgba(255,255,255,0.1);margin:14px 0}}

/* ── CENTER PANEL ── */
.center-panel{{
  flex:1;
  min-width:0;
  padding:28px 24px;
  overflow-y:auto;
}}

/* ── RIGHT PANEL ── */
.right-panel{{
  width:20%;
  min-width:160px;
  position:sticky;
  top:0;
  height:100vh;
  overflow-y:auto;
  background:rgba(0,20,60,0.75);
  backdrop-filter:blur(8px);
  border-left:1px solid rgba(255,215,0,0.2);
  padding:20px 12px;
  flex-shrink:0;
}}
.right-panel::-webkit-scrollbar{{width:4px}}
.right-panel::-webkit-scrollbar-thumb{{background:rgba(255,215,0,0.3);border-radius:2px}}
.right-title{{font-size:11px;font-weight:700;color:#FFD700;text-transform:uppercase;letter-spacing:1px;margin-bottom:14px;padding-bottom:8px;border-bottom:1px solid rgba(255,215,0,0.25)}}

/* ── Section headings ── */
h1{{font-size:22px;font-weight:700;color:#fff;margin-bottom:4px}}
.subtitle{{color:#c8d8f0;font-size:12px;margin-bottom:28px}}
h2{{font-size:15px;font-weight:600;color:#fff;border-left:3px solid #FFD700;padding-left:10px;margin:32px 0 14px}}

/* ── White card wrapper ── */
.card-wrap{{background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.12)}}
.card-wrap table{{width:100%;border-collapse:collapse}}
.card-wrap th{{background:#f7f8fa;font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.4px;padding:9px 12px;text-align:left;border-bottom:1px solid #e5e7eb;color:#57606a}}
.card-wrap td{{padding:8px 12px;border-bottom:1px solid #f0f2f5;font-size:12px;color:#374151}}
.card-wrap tr:last-child td{{border-bottom:none}}
.card-wrap tr:hover td{{background:#f7f8fa}}

/* ── Scrollable tbody ── */
.scroll-wrap{{background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.12)}}
.scroll-wrap table{{table-layout:fixed;width:100%;border-collapse:collapse}}
.scroll-wrap thead{{display:table;width:100%;table-layout:fixed}}
.scroll-wrap thead th{{background:#f7f8fa;font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.4px;padding:9px 12px;text-align:left;border-bottom:1px solid #e5e7eb;color:#57606a}}
.scroll-wrap tbody{{display:block;max-height:330px;overflow-y:auto;width:100%}}
.scroll-wrap tbody tr{{display:table;width:100%;table-layout:fixed}}
.scroll-wrap td{{padding:8px 12px;border-bottom:1px solid #f0f2f5;font-size:12px;color:#374151}}
.scroll-wrap tr:last-child td{{border-bottom:none}}
.scroll-wrap tr:hover td{{background:#f7f8fa}}
.scroll-wrap tbody::-webkit-scrollbar{{width:5px}}
.scroll-wrap tbody::-webkit-scrollbar-track{{background:#f7f8fa}}
.scroll-wrap tbody::-webkit-scrollbar-thumb{{background:#d1d5db;border-radius:3px}}

/* ── KPI strip ── */
.kpi-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;margin-bottom:24px}}
.kpi{{background:#fff;border-radius:8px;padding:12px 14px;box-shadow:0 2px 6px rgba(0,0,0,.1)}}
.kpi-label{{font-size:10px;color:#57606a;text-transform:uppercase;letter-spacing:.5px;margin-bottom:3px}}
.kpi-value{{font-size:19px;font-weight:700;color:#003087}}
.kpi-unit{{font-size:11px;font-weight:400;color:#57606a;margin-left:2px}}

/* ── Chart grid ── */
.chart-grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:24px}}
.chart-grid.full{{grid-template-columns:1fr}}
.chart-box{{background:#fff;border-radius:10px;padding:14px;box-shadow:0 2px 8px rgba(0,0,0,.1)}}
.chart-label{{font-size:10px;font-weight:700;color:#57606a;text-transform:uppercase;letter-spacing:.5px;margin-bottom:8px}}

/* ── Colour classes ── */
.pos{{color:#16a34a;font-weight:600}}
.neg{{color:#dc2626;font-weight:600}}

/* ── Insights ── */
.insight-box{{background:#fff;border-radius:10px;padding:16px 20px;box-shadow:0 2px 8px rgba(0,0,0,.1);margin-bottom:24px}}
.insight-box ul{{list-style:disc;padding-left:18px;line-height:2;font-size:13px;color:#374151}}

/* ── Section divider ── */
.sec-divider{{border:none;border-top:1px solid rgba(255,255,255,0.12);margin:8px 0 32px}}

/* ── Footer ── */
.footer{{text-align:center;font-size:11px;color:#94a3b8;padding:20px 0 10px;border-top:1px solid rgba(255,255,255,0.1);margin-top:20px}}

/* ── Responsive ── */
@media(max-width:900px){{
  .left-panel,.right-panel{{display:none}}
  .center-panel{{padding:16px}}
  .chart-grid{{grid-template-columns:1fr}}
}}
</style>
</head>
<body>
<div class="shell">

  <!-- ════════════ LEFT PANEL ════════════ -->
  <nav class="left-panel">
    <div class="brand">
      <div class="brand-name">St. Aloysius<br>University</div>
      <div class="brand-sub">Data Analytics</div>
    </div>

    <div class="nav-label">Overview</div>
    <a class="nav-link active" href="#overview">📋 Dataset Overview</a>
    <a class="nav-link" href="#top10">🏆 Top 10 Countries</a>

    <hr class="nav-divider">
    <div class="nav-label">Analysis</div>
    <a class="nav-link" href="#stats">📐 Descriptive Stats</a>
    <a class="nav-link" href="#charts">📊 Population Charts</a>
    <a class="nav-link" href="#trend">📈 Growth Trends</a>

    <hr class="nav-divider">
    <div class="nav-label">Deep Dive</div>
    <a class="nav-link" href="#growth">🌱 Growth Rates</a>
    <a class="nav-link" href="#density">🏙️ Density</a>
    <a class="nav-link" href="#insights">💡 Key Insights</a>

    <hr class="nav-divider">
    <div style="font-size:10px;color:#475569;text-align:center;padding:8px 4px">
      Dataset: 234 countries<br>Years: 1970–2023<br>Source: world_population_data.csv
    </div>
  </nav>

  <!-- ════════════ CENTER PANEL ════════════ -->
  <main class="center-panel">

    <!-- Header -->
    <h1>🌍 World Population Analysis</h1>
    <div class="subtitle">Analysed with Python (pandas · matplotlib · seaborn) &nbsp;·&nbsp; 234 countries &nbsp;·&nbsp; 1970–2023</div>

    <!-- ── Section 1: Overview KPIs ── -->
    <section id="overview">
      <h2>Dataset Overview</h2>
      <div class="kpi-grid">
        <div class="kpi"><div class="kpi-label">Countries</div><div class="kpi-value">234</div></div>
        <div class="kpi"><div class="kpi-label">Continents</div><div class="kpi-value">6</div></div>
        <div class="kpi"><div class="kpi-label">Columns</div><div class="kpi-value">17</div></div>
        <div class="kpi"><div class="kpi-label">Missing Values</div><div class="kpi-value">0</div></div>
        <div class="kpi"><div class="kpi-label">Duplicates</div><div class="kpi-value">0</div></div>
        <div class="kpi"><div class="kpi-label">World Pop 2023</div><div class="kpi-value">8.04<span class="kpi-unit">B</span></div></div>
        <div class="kpi"><div class="kpi-label">Avg Growth Rate</div><div class="kpi-value">0.97<span class="kpi-unit">%</span></div></div>
        <div class="kpi"><div class="kpi-label">Median Pop</div><div class="kpi-value">5.6<span class="kpi-unit">M</span></div></div>
      </div>
    </section>

    <!-- ── Section 2: Top 10 Table ── -->
    <section id="top10">
      <h2>Top 10 Most Populous Countries — 2023</h2>
      <div class="scroll-wrap">
        <table>
          <thead><tr>
            <th style="width:28%">Country</th>
            <th style="width:22%">Continent</th>
            <th style="width:18%">Population</th>
            <th style="width:16%">World %</th>
            <th style="width:16%">Growth</th>
          </tr></thead>
          <tbody>{top10_rows}</tbody>
        </table>
      </div>
    </section>

    <!-- ── Section 3: Descriptive Stats ── -->
    <section id="stats">
      <h2>Descriptive Statistics</h2>
      <div class="card-wrap">
        <table>
          <thead><tr><th>Metric</th><th>2023 Population</th><th>Growth Rate</th><th>Area (km²)</th><th>Density /km²</th><th>World %</th></tr></thead>
          <tbody>
            <tr><td><b>Mean</b></td><td>{fmt_num(stats["pop_2023"]["mean"])}</td><td>{stats["growth_rate"]["mean"]:.2f}%</td><td>{stats["area"]["mean"]:,.0f}</td><td>{stats["density"]["mean"]:,.0f}</td><td>{stats["world_pct"]["mean"]:.3f}%</td></tr>
            <tr><td><b>Median</b></td><td>{fmt_num(stats["pop_2023"]["median"])}</td><td>{stats["growth_rate"]["median"]:.2f}%</td><td>{stats["area"]["median"]:,.0f}</td><td>{stats["density"]["median"]:,.0f}</td><td>{stats["world_pct"]["median"]:.3f}%</td></tr>
            <tr><td><b>Std Dev</b></td><td>{fmt_num(stats["pop_2023"]["std"])}</td><td>{stats["growth_rate"]["std"]:.2f}%</td><td>{stats["area"]["std"]:,.0f}</td><td>{stats["density"]["std"]:,.0f}</td><td>{stats["world_pct"]["std"]:.3f}%</td></tr>
            <tr><td><b>Min</b></td><td>{fmt_num(stats["pop_2023"]["min"])}</td><td class="neg">{stats["growth_rate"]["min"]:.2f}%</td><td>{stats["area"]["min"]:,.2f}</td><td>{stats["density"]["min"]:,.0f}</td><td>{stats["world_pct"]["min"]:.3f}%</td></tr>
            <tr><td><b>Max</b></td><td>{fmt_num(stats["pop_2023"]["max"])}</td><td class="pos">{stats["growth_rate"]["max"]:.2f}%</td><td>{stats["area"]["max"]:,.0f}</td><td>{stats["density"]["max"]:,.0f}</td><td>{stats["world_pct"]["max"]:.2f}%</td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <!-- ── Section 4: Charts ── -->
    <section id="charts">
      <h2>Population Distribution Charts</h2>
      <div class="chart-grid">
        <div class="chart-box">
          <div class="chart-label">Top 10 Most Populous Countries — 2023</div>
          {img("top10_bar")}
        </div>
        <div class="chart-box">
          <div class="chart-label">World Population Share by Continent</div>
          {img("continent_pie")}
        </div>
      </div>
    </section>

    <!-- ── Section 5: Trend ── -->
    <section id="trend">
      <h2>Population Growth Trend 1970–2023</h2>
      <div class="chart-grid full">
        <div class="chart-box">
          <div class="chart-label">Top 7 Countries — 1970 to 2023</div>
          {img("trend_line")}
        </div>
      </div>
    </section>

    <!-- ── Section 6: Growth Rates ── -->
    <section id="growth">
      <h2>Growth Rate Analysis</h2>
      <div class="chart-grid full">
        <div class="chart-box">
          <div class="chart-label">Fastest & Slowest Growing Countries</div>
          {img("growth_bar")}
        </div>
      </div>
      <div class="chart-grid">
        <div class="card-wrap">
          <table>
            <thead><tr><th colspan="3">🚀 Fastest Growing (Top 10)</th></tr><tr><th>Country</th><th>Continent</th><th>Rate</th></tr></thead>
            <tbody>{fast_rows}</tbody>
          </table>
        </div>
        <div class="card-wrap">
          <table>
            <thead><tr><th colspan="3">📉 Declining (Top 10)</th></tr><tr><th>Country</th><th>Continent</th><th>Rate</th></tr></thead>
            <tbody>{slow_rows}</tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- ── Section 7: Density ── -->
    <section id="density">
      <h2>Population Density</h2>
      <div class="chart-grid">
        <div class="chart-box">
          <div class="chart-label">Top 10 Most Densely Populated</div>
          {img("density_bar")}
        </div>
        <div class="chart-box">
          <div class="chart-label">Average Growth Rate by Continent</div>
          {img("cont_growth")}
        </div>
      </div>
      <div class="card-wrap">
        <table>
          <thead><tr><th>Country</th><th>Continent</th><th>Density (per km²)</th></tr></thead>
          <tbody>{dense_rows}</tbody>
        </table>
      </div>
    </section>

    <!-- ── Section 8: Insights ── -->
    <section id="insights">
      <h2>Key Insights</h2>
      <div class="insight-box">
        <ul>
          <li><strong>Asia dominates</strong> — 4.75B people, the largest share of world population by far.</li>
          <li><strong>India overtook China</strong> in 2023 as the world's most populous country.</li>
          <li><strong>Africa has the fastest average growth</strong> at 2.13%/year — driven by Niger, DR Congo &amp; Chad.</li>
          <li><strong>Ukraine is shrinking fastest</strong> at −7.45% — a direct impact of geopolitical conflict.</li>
          <li><strong>Macau is the densest</strong> territory at 21,403 people per km².</li>
          <li><strong>Top 10 countries</strong> hold ~60% of world population; 224 countries share the rest.</li>
          <li><strong>Europe is ageing</strong> — 6 of the 10 slowest-growing / declining countries are in Europe.</li>
        </ul>
      </div>
    </section>

    <div class="footer">Made with IBM Bob &nbsp;·&nbsp; St. Aloysius University &nbsp;·&nbsp; Data Analytics Report</div>
  </main>

  <!-- ════════════ RIGHT PANEL ════════════ -->
  <aside class="right-panel">

    <div class="right-title">Quick Facts</div>
    {facts_html}

    <div style="margin-top:20px;margin-bottom:10px;font-size:11px;font-weight:700;color:#FFD700;text-transform:uppercase;letter-spacing:1px;padding-bottom:8px;border-bottom:1px solid rgba(255,215,0,0.25)">
      Pop. by Continent
    </div>
    {cont_bars}

    <div style="margin-top:20px;margin-bottom:10px;font-size:11px;font-weight:700;color:#FFD700;text-transform:uppercase;letter-spacing:1px;padding-bottom:8px;border-bottom:1px solid rgba(255,215,0,0.25)">
      Data Quality
    </div>
    <div style="font-size:12px;color:#c8d8f0;line-height:2">
      <div>✅ No missing values</div>
      <div>✅ No duplicates</div>
      <div>✅ % columns cleaned</div>
      <div>✅ Types normalised</div>
      <div>✅ 234 rows verified</div>
    </div>

    <div style="margin-top:20px;margin-bottom:10px;font-size:11px;font-weight:700;color:#FFD700;text-transform:uppercase;letter-spacing:1px;padding-bottom:8px;border-bottom:1px solid rgba(255,215,0,0.25)">
      Tools Used
    </div>
    <div style="font-size:11px;color:#94a3b8;line-height:2.2">
      🐍 Python 3.14<br>
      📦 pandas<br>
      📊 matplotlib<br>
      🎨 seaborn<br>
      🌐 HTML / CSS
    </div>

  </aside>

</div>

<style>
/* Scroll-spy highlight via :target pseudo-class */
section:target h2 {{ color:#FFD700 }}
</style>
</body>
</html>"""

with open('output/world_population_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('3-panel HTML report saved.')
print(f'File size: {len(html)//1024} KB')
