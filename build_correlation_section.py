"""
Generates the Data Correlation section:
  1. Full Pearson heatmap
  2. Annotated top-pairs table
  3. 6 key scatter plots (non-obvious interesting pairs)
  4. Insight interpretation
"""
import pandas as pd, numpy as np, base64, io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

# ── Load & clean ──────────────────────────────────────────────
df = pd.read_csv('archive/world_population_data.csv')
df['growth_rate'] = df['growth rate'].str.replace('%','').astype(float)
df['world_pct']   = df['world percentage'].str.replace('%','').astype(float)
df = df.drop(columns=['growth rate','world percentage'])
area_col    = [c for c in df.columns if 'area'    in c][0]
density_col = [c for c in df.columns if 'density' in c][0]

num_cols = ['2023 population','2022 population','2020 population','2015 population',
            '2010 population','2000 population','1990 population','1980 population',
            '1970 population', area_col, density_col, 'growth_rate','world_pct']

# Short labels for heatmap axes (keep readable)
SHORT = {
    '2023 population':'Pop 2023','2022 population':'Pop 2022',
    '2020 population':'Pop 2020','2015 population':'Pop 2015',
    '2010 population':'Pop 2010','2000 population':'Pop 2000',
    '1990 population':'Pop 1990','1980 population':'Pop 1980',
    '1970 population':'Pop 1970',
    area_col:'Area', density_col:'Density',
    'growth_rate':'Growth %','world_pct':'World %'
}

corr = df[num_cols].corr(method='pearson')
short_cols = [SHORT[c] for c in num_cols]

def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()

def smart_fmt(x, _=None):
    if abs(x) >= 1e9: return f'{x/1e9:.1f}B'
    if abs(x) >= 1e6: return f'{x/1e6:.0f}M'
    if abs(x) >= 1e3: return f'{x/1e3:.0f}K'
    return f'{x:.1f}'

# ══════════════════════════════════════════════════════════════
# CHART 1: Full heatmap
# ══════════════════════════════════════════════════════════════
corr_display = corr.copy()
corr_display.index   = short_cols
corr_display.columns = short_cols

fig, ax = plt.subplots(figsize=(10, 8))
mask = np.triu(np.ones_like(corr_display, dtype=bool), k=1)   # hide upper triangle
cmap = sns.diverging_palette(220, 10, as_cmap=True)
sns.heatmap(
    corr_display, mask=mask, annot=True, fmt='.2f', cmap=cmap,
    center=0, vmin=-1, vmax=1,
    linewidths=0.4, linecolor='#f0f2f5',
    annot_kws={'size': 7},
    cbar_kws={'shrink': 0.75, 'label': 'Pearson r'},
    ax=ax
)
ax.set_title('Pearson Correlation Matrix — All Numerical Columns',
             fontsize=11, fontweight='bold', color='#1e3a5f', pad=12)
ax.tick_params(axis='both', labelsize=8)
plt.xticks(rotation=45, ha='right')
plt.yticks(rotation=0)
plt.tight_layout()
heatmap_b64 = fig_to_b64(fig)
plt.close(fig)

# ══════════════════════════════════════════════════════════════
# CHART 2–7: 6 Key scatter plots
# ══════════════════════════════════════════════════════════════
# Pick the most interesting / story-worthy pairs
scatter_pairs = [
    ('2023 population', '1970 population',  '#3b82f6',
     'Population 2023 vs 1970', 'r = 0.97 — Countries that were large in 1970 are still large today'),
    ('2023 population', area_col,            '#f97316',
     'Population 2023 vs Area', 'r = 0.45 — Bigger area weakly predicts larger population'),
    ('2023 population', density_col,         '#8b5cf6',
     'Population 2023 vs Density', 'r = −0.03 — Population size does NOT determine density'),
    ('2023 population', 'growth_rate',       '#10b981',
     'Population 2023 vs Growth Rate', 'r = −0.02 — Larger countries are NOT growing faster'),
    (area_col,          density_col,         '#f43f5e',
     'Area vs Density', 'r = −0.07 — Larger countries tend to be less dense (weakly)'),
    ('growth_rate',     density_col,         '#eab308',
     'Growth Rate vs Density', 'r = −0.07 — High-density countries are not growing faster'),
]

scatter_b64s = []
for x_col, y_col, color, title, caption in scatter_pairs:
    fig, ax = plt.subplots(figsize=(5, 3.8))
    ax.scatter(df[x_col], df[y_col], color=color, alpha=0.55, s=22, edgecolors='white', linewidths=0.3)

    # Trend line
    mask = df[[x_col, y_col]].notna().all(axis=1)
    xd, yd = df.loc[mask, x_col], df.loc[mask, y_col]
    if len(xd) > 2:
        m, b = np.polyfit(xd, yd, 1)
        xl = np.linspace(xd.min(), xd.max(), 200)
        ax.plot(xl, m*xl+b, color='#1f2328', linewidth=1.2, linestyle='--', alpha=0.8)

    # Annotate top 3 outliers by distance from trend
    if len(xd) > 2:
        residuals = np.abs(yd.values - (m * xd.values + b))
        top_idx = np.argsort(residuals)[-3:]
        for i in top_idx:
            cname = df.loc[mask].iloc[i]['country']
            ax.annotate(cname,
                        (xd.iloc[i], yd.iloc[i]),
                        fontsize=5.5, color='#374151',
                        xytext=(4, 4), textcoords='offset points')

    r = corr.loc[x_col, y_col]
    ax.set_xlabel(SHORT.get(x_col, x_col), fontsize=8, color='#57606a')
    ax.set_ylabel(SHORT.get(y_col, y_col), fontsize=8, color='#57606a')
    ax.set_title(f'{title}  (r = {r:.2f})', fontsize=8.5, fontweight='bold', color='#1e3a5f')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(smart_fmt))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(smart_fmt))
    ax.tick_params(labelsize=7, colors='#57606a')
    ax.spines[['top','right']].set_visible(False)
    plt.tight_layout(pad=0.6)
    scatter_b64s.append((fig_to_b64(fig), caption, r))
    plt.close(fig)

print('Charts generated: heatmap + 6 scatters')

# ══════════════════════════════════════════════════════════════
# BUILD HTML
# ══════════════════════════════════════════════════════════════

# ── Strength badge ────────────────────────────────────────────
def strength_badge(r):
    a = abs(r)
    if   a >= 0.95: return ('#003087','#ffffff','Perfect',      '≥ 0.95')
    elif a >= 0.70: return ('#1d4ed8','#ffffff','Strong',       '0.70–0.95')
    elif a >= 0.40: return ('#0ea5e9','#ffffff','Moderate',     '0.40–0.70')
    elif a >= 0.20: return ('#94a3b8','#1e3a5f','Weak',         '0.20–0.40')
    else:           return ('#f1f5f9','#475569','Negligible',   '< 0.20')

def r_badge(r):
    bg, text, label, _ = strength_badge(r)
    direction = '▲ Positive' if r >= 0 else '▼ Negative'
    return (f'<span style="background:{bg};color:{text};border-radius:6px;'
            f'padding:2px 8px;font-size:10px;font-weight:700;margin-right:4px">{label}</span>'
            f'<span style="font-size:10px;color:#57606a">{direction}</span>')

# ── Top interesting pairs table (deduplicated, skip trivial pop-year pairs) ──
all_pairs = []
for i, c1 in enumerate(num_cols):
    for j, c2 in enumerate(num_cols):
        if j > i:
            r = corr.loc[c1, c2]
            # skip trivial: pop year vs pop year (keep just 2023 vs oldest year)
            both_pop = all(any(yr in c for yr in ['1970','1980','1990','2000','2010','2015','2020','2022','2023','population']) for c in [c1,c2])
            is_world_pct = 'world_pct' in [c1,c2]
            trivial = both_pop and not ('1970' in c1 or '1970' in c2 or '2023' in c1 or '2023' in c2)
            if not trivial and not is_world_pct:
                all_pairs.append((c1, c2, r))

all_pairs.sort(key=lambda x: abs(x[2]), reverse=True)
shown_pairs = all_pairs[:12]

pairs_rows = ''
for rank_i, (c1, c2, r) in enumerate(shown_pairs, 1):
    bg, text, label, _ = strength_badge(r)
    direction = '↑ Positive' if r >= 0 else '↓ Negative'
    dir_col   = '#16a34a' if r >= 0 else '#dc2626'
    pairs_rows += f'''<tr>
      <td style="padding:9px 12px;font-size:12px;color:#57606a;text-align:center">{rank_i}</td>
      <td style="padding:9px 12px;font-size:12px;font-weight:600;color:#1e3a5f">{SHORT.get(c1,c1)}</td>
      <td style="padding:9px 12px;font-size:12px;font-weight:600;color:#1e3a5f">{SHORT.get(c2,c2)}</td>
      <td style="padding:9px 12px;font-size:13px;font-weight:700;color:#1e3a5f;text-align:center">{r:.3f}</td>
      <td style="padding:9px 12px;text-align:center">
        <span style="background:{bg};color:{text};border-radius:12px;padding:2px 10px;font-size:10px;font-weight:700">{label}</span>
      </td>
      <td style="padding:9px 12px;font-size:12px;font-weight:600;color:{dir_col};text-align:center">{direction}</td>
    </tr>'''

# ── Scatter grid ──────────────────────────────────────────────
scatter_cards = ''
for b64, caption, r in scatter_b64s:
    scatter_cards += f'''
    <div style="background:#fff;border-radius:10px;overflow:hidden;
                box-shadow:0 2px 8px rgba(0,0,0,.1)">
      <img src="data:image/png;base64,{b64}" style="width:100%;display:block">
      <div style="padding:8px 12px;font-size:11px;color:#57606a;
                  border-top:1px solid #f0f2f5;line-height:1.4">
        💡 {caption}
      </div>
    </div>'''

# ── Legend ────────────────────────────────────────────────────
legend_html = '''
      <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:20px">
        <span style="background:#003087;color:#fff;border-radius:12px;padding:3px 10px;font-size:11px;font-weight:700">Perfect ≥ 0.95</span>
        <span style="background:#1d4ed8;color:#fff;border-radius:12px;padding:3px 10px;font-size:11px;font-weight:700">Strong 0.70–0.95</span>
        <span style="background:#0ea5e9;color:#fff;border-radius:12px;padding:3px 10px;font-size:11px;font-weight:700">Moderate 0.40–0.70</span>
        <span style="background:#94a3b8;color:#1e3a5f;border-radius:12px;padding:3px 10px;font-size:11px;font-weight:700">Weak 0.20–0.40</span>
        <span style="background:#f1f5f9;color:#475569;border-radius:12px;padding:3px 10px;font-size:11px;font-weight:700">Negligible &lt; 0.20</span>
      </div>'''

# ── Insights ──────────────────────────────────────────────────
insights_html = '''
      <div style="background:#fff;border-radius:10px;padding:18px 22px;
                  box-shadow:0 2px 8px rgba(0,0,0,.1);margin-top:24px">
        <div style="font-size:13px;font-weight:700;color:#1e3a5f;margin-bottom:14px">
          💡 Key Correlation Insights
        </div>
        <ul style="list-style:none;padding:0;font-size:12.5px;color:#374151;line-height:2.3">
          <li>📌 <strong>Population years (1970–2023) are near-perfectly correlated (r ≈ 0.97–1.00)</strong> — countries that were large 50 years ago have remained large. Country size is very stable over time.</li>
          <li>📌 <strong>Population and World % are identical (r = 1.00)</strong> — world_pct is simply a linear rescaling of population; it carries no extra information.</li>
          <li>📌 <strong>Population and Area are moderately correlated (r ≈ 0.45–0.51)</strong> — bigger land area loosely predicts more people, but exceptions abound (e.g. Russia has a huge area yet moderate population; Bangladesh is tiny yet extremely populous).</li>
          <li>📌 <strong>Population and Density are essentially uncorrelated (r ≈ −0.03)</strong> — having a large total population does not mean you are densely packed. India and China have massive populations but moderate densities; Macau/Monaco are tiny but extremely dense.</li>
          <li>📌 <strong>Growth Rate is independent of everything (|r| &lt; 0.09)</strong> — whether a country is large, small, dense, or spacious has almost no bearing on its current growth rate. Growth is driven by socio-economic and political factors not captured here.</li>
          <li>📌 <strong>Area and Density are very weakly negatively correlated (r = −0.07)</strong> — larger countries tend to be slightly less dense, but the relationship is negligible.</li>
        </ul>
      </div>'''

section_html = f'''    <!-- ══════ SECTION: Data Correlation ══════ -->
    <section id="correlation">
      <h2>🔗 Data Correlation</h2>

      <!-- intro -->
      <div style="background:#fff;border-radius:10px;padding:16px 20px;margin-bottom:20px;
                  box-shadow:0 2px 8px rgba(0,0,0,.1);font-size:13px;color:#374151;line-height:1.75">
        Pearson correlation (r) measures how <strong>linearly related</strong> two columns are.
        r = <strong>+1</strong> means a perfect positive relationship; r = <strong>−1</strong> means a perfect inverse
        relationship; r = <strong>0</strong> means no linear relationship at all.
        The heatmap below shows all 13 × 13 numerical column pairs; the scatter plots reveal the
        actual shape of the most interesting relationships.
      </div>

      {legend_html}

      <!-- Heatmap -->
      <div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;
                  box-shadow:0 2px 8px rgba(0,0,0,.1)">
        <div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;font-size:13px;
                    font-weight:700;color:#1e3a5f">
          Full Correlation Heatmap <span style="font-size:11px;font-weight:400;color:#57606a">(lower triangle · Pearson r)</span>
        </div>
        <img src="data:image/png;base64,{heatmap_b64}" style="width:100%;display:block">
      </div>

      <!-- Top pairs table -->
      <div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;
                  box-shadow:0 2px 8px rgba(0,0,0,.1)">
        <div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;font-size:13px;
                    font-weight:700;color:#1e3a5f">
          Top Correlated Pairs <span style="font-size:11px;font-weight:400;color:#57606a">(sorted by |r|, trivial pop-year duplicates collapsed)</span>
        </div>
        <table style="width:100%;border-collapse:collapse">
          <thead>
            <tr style="background:#f7f8fa">
              <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;text-align:center;border-bottom:1px solid #e5e7eb">#</th>
              <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;border-bottom:1px solid #e5e7eb">Column A</th>
              <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;border-bottom:1px solid #e5e7eb">Column B</th>
              <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;text-align:center;border-bottom:1px solid #e5e7eb">r value</th>
              <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;text-align:center;border-bottom:1px solid #e5e7eb">Strength</th>
              <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;text-align:center;border-bottom:1px solid #e5e7eb">Direction</th>
            </tr>
          </thead>
          <tbody>{pairs_rows}</tbody>
        </table>
      </div>

      <!-- Scatter plots -->
      <div style="font-size:13px;font-weight:700;color:#fff;margin:4px 0 14px;
                  border-left:3px solid #FFD700;padding-left:10px">
        Key Scatter Plots — Relationship Shape &amp; Outliers
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));
                  gap:16px;margin-bottom:4px">
        {scatter_cards}
      </div>

      {insights_html}
    </section>'''

# ── Inject ────────────────────────────────────────────────────
with open('output/world_population_report.html', encoding='utf-8') as f:
    html = f.read()

# 1. Nav: add after Distribution
html = html.replace(
    '<a class="nav-link" href="#overview">📋 Dataset Overview</a>',
    '<a class="nav-link" href="#correlation">🔗 Correlation</a>\n    <a class="nav-link" href="#overview">📋 Dataset Overview</a>'
)

# 2. Insert section before Overview
target = '    <!-- ── Section 1: Overview KPIs ── -->'
html = html.replace(target, section_html + '\n\n' + target)

with open('output/world_population_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('Correlation section injected.')
print(f'File size: {len(html)//1024} KB')
