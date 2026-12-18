"""
Generates histogram + box-plot pairs for every numerical column,
then injects the 'Data Distribution' section into the report.
"""
import pandas as pd, numpy as np, base64, io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from scipy.stats import skew, kurtosis

# ── Load & clean ──────────────────────────────────────────────
df = pd.read_csv('archive/world_population_data.csv')
df['growth_rate'] = df['growth rate'].str.replace('%','').astype(float)
df['world_pct']   = df['world percentage'].str.replace('%','').astype(float)
df = df.drop(columns=['growth rate','world percentage'])
area_col    = [c for c in df.columns if 'area'    in c][0]
density_col = [c for c in df.columns if 'density' in c][0]

# ── Column groups ─────────────────────────────────────────────
pop_cols = ['2023 population','2022 population','2020 population',
            '2015 population','2010 population','2000 population',
            '1990 population','1980 population','1970 population']
other_cols = [area_col, density_col, 'growth_rate', 'world_pct']

# colour palette per group
GROUP_COLOR = {
    'pop':     '#3b82f6',   # blue
    'area':    '#f97316',   # orange
    'density': '#8b5cf6',   # purple
    'growth':  '#10b981',   # green
    'world':   '#f43f5e',   # rose
}
COL_COLOR = {c: GROUP_COLOR['pop'] for c in pop_cols}
COL_COLOR[area_col]    = GROUP_COLOR['area']
COL_COLOR[density_col] = GROUP_COLOR['density']
COL_COLOR['growth_rate'] = GROUP_COLOR['growth']
COL_COLOR['world_pct']   = GROUP_COLOR['world']

# ── Helper: fig → base64 ──────────────────────────────────────
def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()

# ── Helper: smart formatter ───────────────────────────────────
def smart_fmt(x, _=None):
    if abs(x) >= 1e9:  return f'{x/1e9:.1f}B'
    if abs(x) >= 1e6:  return f'{x/1e6:.0f}M'
    if abs(x) >= 1e3:  return f'{x/1e3:.0f}K'
    return f'{x:.1f}'

# ── Helper: distribution shape label ─────────────────────────
def dist_label(s, k):
    if   s >  2:   shape = 'Heavy Right-Skewed'
    elif s >  0.5: shape = 'Right-Skewed'
    elif s < -2:   shape = 'Heavy Left-Skewed'
    elif s < -0.5: shape = 'Left-Skewed'
    else:          shape = 'Near-Normal'
    if k > 3:      shape += ' · Leptokurtic'
    return shape

SHAPE_BADGE_COLOR = {
    'Heavy Right-Skewed': ('#fef3c7','#d97706'),
    'Right-Skewed':       ('#fef9c3','#ca8a04'),
    'Heavy Left-Skewed':  ('#ede9fe','#7c3aed'),
    'Left-Skewed':        ('#f3e8ff','#9333ea'),
    'Near-Normal':        ('#dcfce7','#16a34a'),
}

def shape_badge(label):
    base = label.split(' · ')[0]
    bg, text = SHAPE_BADGE_COLOR.get(base, ('#f1f5f9','#475569'))
    return (f'<span style="background:{bg};color:{text};border-radius:12px;'
            f'padding:2px 10px;font-size:10px;font-weight:700">{label}</span>')

# ── Generate chart for each column ───────────────────────────
charts = {}
stats_data = {}

all_num_cols = pop_cols + other_cols
for col in all_num_cols:
    data   = df[col].dropna()
    color  = COL_COLOR[col]
    sk     = skew(data)
    ku     = kurtosis(data)
    q1,med,q3 = data.quantile(.25), data.median(), data.quantile(.75)
    iqr    = q3 - q1
    outliers = ((data < q1 - 1.5*iqr) | (data > q3 + 1.5*iqr)).sum()

    stats_data[col] = {
        'mean': data.mean(), 'median': med, 'std': data.std(),
        'skew': sk, 'kurt': ku, 'q1': q1, 'q3': q3,
        'min': data.min(), 'max': data.max(), 'outliers': outliers,
        'shape': dist_label(sk, ku)
    }

    # ── Figure: histogram (top) + box plot (bottom) ──────────
    fig, (ax_hist, ax_box) = plt.subplots(
        2, 1, figsize=(5.5, 4.2),
        gridspec_kw={'height_ratios': [3, 1], 'hspace': 0.08}
    )
    fig.patch.set_facecolor('#ffffff')

    # Histogram
    ax_hist.hist(data, bins=30, color=color, alpha=0.78, edgecolor='white', linewidth=0.5)
    ax_hist.axvline(data.mean(),   color='#1f2328', linestyle='--', linewidth=1.2, label=f'Mean')
    ax_hist.axvline(data.median(), color='#ef4444',  linestyle='-',  linewidth=1.2, label=f'Median')
    ax_hist.set_ylabel('Count', fontsize=8, color='#57606a')
    ax_hist.tick_params(axis='both', labelsize=7, colors='#57606a')
    ax_hist.xaxis.set_major_formatter(mticker.FuncFormatter(smart_fmt))
    ax_hist.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{int(x)}'))
    ax_hist.set_title(col, fontsize=9, fontweight='bold', color='#1e3a5f', pad=6)
    ax_hist.legend(fontsize=7, framealpha=0.7)
    ax_hist.spines[['top','right']].set_visible(False)
    ax_hist.set_xticklabels([])

    # Box plot
    bp = ax_box.boxplot(data, orientation='horizontal', patch_artist=True,
                        medianprops=dict(color='#ef4444', linewidth=1.5),
                        boxprops=dict(facecolor=color, alpha=0.6, linewidth=0.8),
                        whiskerprops=dict(linewidth=0.8),
                        capprops=dict(linewidth=0.8),
                        flierprops=dict(marker='o', markersize=2, color=color, alpha=0.4))
    ax_box.xaxis.set_major_formatter(mticker.FuncFormatter(smart_fmt))
    ax_box.tick_params(axis='x', labelsize=7, colors='#57606a')
    ax_box.tick_params(axis='y', left=False, labelleft=False)
    ax_box.spines[['top','right','left']].set_visible(False)

    plt.tight_layout(pad=0.5)
    charts[col] = fig_to_b64(fig)
    plt.close(fig)

print('Charts generated:', len(charts))

# ── Build column cards HTML ───────────────────────────────────
def stat_pill(label, value):
    return (f'<div style="text-align:center;padding:5px 8px;background:#f7f8fa;'
            f'border-radius:6px;min-width:60px">'
            f'<div style="font-size:9px;color:#57606a;text-transform:uppercase;letter-spacing:.4px">{label}</div>'
            f'<div style="font-size:11px;font-weight:700;color:#1e3a5f">{value}</div>'
            f'</div>')

def fmt_v(v):
    if abs(v) >= 1e9:  return f'{v/1e9:.2f}B'
    if abs(v) >= 1e6:  return f'{v/1e6:.1f}M'
    if abs(v) >= 1e3:  return f'{v/1e3:.1f}K'
    return f'{v:.2f}'

# Group headings
GROUPS = [
    ('📅 Population Columns (by Year)', pop_cols),
    ('🌐 Geographic & Rate Columns',    other_cols),
]

section_parts = ''
for group_title, cols in GROUPS:
    cards_html = ''
    for col in cols:
        s      = stats_data[col]
        color  = COL_COLOR[col]
        badge  = shape_badge(s['shape'])
        img    = f'<img src="data:image/png;base64,{charts[col]}" style="width:100%">'

        pills = (
            stat_pill('Mean',     fmt_v(s['mean']))   +
            stat_pill('Median',   fmt_v(s['median'])) +
            stat_pill('Std Dev',  fmt_v(s['std']))    +
            stat_pill('Skew',     f"{s['skew']:.2f}") +
            stat_pill('Outliers', str(int(s['outliers'])))
        )

        cards_html += f'''
<div style="background:#fff;border-radius:10px;overflow:hidden;
            box-shadow:0 2px 8px rgba(0,0,0,.1);border-top:3px solid {color}">
  <div style="padding:10px 14px 6px">
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:4px">
      <span style="font-size:12px;font-weight:700;color:#1e3a5f">{col}</span>
      {badge}
    </div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px">{pills}</div>
  </div>
  {img}
</div>'''

    section_parts += f'''
      <div style="font-size:13px;font-weight:700;color:#fff;margin:28px 0 14px;
                  border-left:3px solid #FFD700;padding-left:10px">{group_title}</div>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));
                  gap:16px;margin-bottom:8px">
        {cards_html}
      </div>'''

# ── Intro text ────────────────────────────────────────────────
intro = '''
      <div style="background:#fff;border-radius:10px;padding:16px 20px;
                  margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1);
                  font-size:13px;color:#374151;line-height:1.75">
        Each chart below shows a <strong>histogram</strong> (frequency distribution) and a
        <strong>box plot</strong> (spread &amp; outliers) for every numerical column.
        The <span style="color:#1f2328;font-weight:600">dashed black line</span> marks the
        <strong>mean</strong>; the <span style="color:#ef4444;font-weight:600">solid red line</span>
        marks the <strong>median</strong>. A large gap between mean and median indicates skewness.
        Skew and kurtosis statistics are shown for each column, along with the distribution shape label.
      </div>'''

# ── Legend ────────────────────────────────────────────────────
legend = '''
      <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:20px">
        <span style="background:#fef3c7;color:#d97706;border-radius:12px;padding:3px 10px;font-size:11px;font-weight:700">Heavy Right-Skewed</span>
        <span style="background:#fef9c3;color:#ca8a04;border-radius:12px;padding:3px 10px;font-size:11px;font-weight:700">Right-Skewed</span>
        <span style="background:#dcfce7;color:#16a34a;border-radius:12px;padding:3px 10px;font-size:11px;font-weight:700">Near-Normal</span>
        <span style="background:#ede9fe;color:#7c3aed;border-radius:12px;padding:3px 10px;font-size:11px;font-weight:700">Heavy Left-Skewed</span>
        <span style="background:#f3e8ff;color:#9333ea;border-radius:12px;padding:3px 10px;font-size:11px;font-weight:700">Left-Skewed</span>
        <span style="margin-left:10px;font-size:11px;color:#c8d8f0;align-self:center">— dashed black = Mean &nbsp;|&nbsp; ── red = Median</span>
      </div>'''

section_html = f'''    <!-- ══════ SECTION: Data Distribution ══════ -->
    <section id="distribution">
      <h2>📊 Data Distribution</h2>
      {intro}
      {legend}
      {section_parts}
    </section>'''

# ── Inject ────────────────────────────────────────────────────
with open('output/world_population_report.html', encoding='utf-8') as f:
    html = f.read()

# 1. Nav: add after Cleaning link
html = html.replace(
    '<a class="nav-link" href="#overview">📋 Dataset Overview</a>',
    '<a class="nav-link" href="#distribution">📊 Distribution</a>\n    <a class="nav-link" href="#overview">📋 Dataset Overview</a>'
)

# 2. Insert section before Overview section
target = '    <!-- ── Section 1: Overview KPIs ── -->'
html = html.replace(target, section_html + '\n\n' + target)

with open('output/world_population_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('Distribution section injected successfully.')
print(f'File size: {len(html)//1024} KB')
