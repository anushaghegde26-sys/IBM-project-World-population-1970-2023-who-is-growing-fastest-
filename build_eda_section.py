"""
Builds and injects the EDA section into the HTML report.
"""
import json, re

with open('output/eda_data.json') as f:
    eda = json.load(f)

stats  = eda['stats']
charts = eda['charts']

col_stats   = stats['col_stats']
kw          = stats['kruskal_wallis']
cont_counts = stats['cont_counts']
cont_pct    = stats['cont_pct']
pop_tiers   = stats['pop_tiers']

COLS = ['2023 population','area_km2','density_km2','growth_rate','world_pct','pop_growth_pct']
CONT_COLORS = {'Africa':'#f97316','Asia':'#3b82f6','Europe':'#8b5cf6',
               'North America':'#10b981','Oceania':'#f43f5e','South America':'#eab308'}

def fmt_v(v):
    try: v = float(v)
    except: return str(v)
    if abs(v)>=1e9: return '%.2fB'%(v/1e9)
    if abs(v)>=1e6: return '%.1fM'%(v/1e6)
    if abs(v)>=1e3: return '{:,.0f}'.format(v)
    return '%.4f'%v if abs(v)<0.01 and v!=0 else '%.2f'%v

def img(key, style="width:100%;display:block"):
    return '<img src="data:image/png;base64,%s" style="%s">' % (charts[key], style)

def th(t, align='left', w=''):
    ws = ';min-width:%s'%w if w else ''
    return '<th style="padding:8px 10px;font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:.4px;color:#57606a;border-bottom:1px solid #e5e7eb;white-space:nowrap;text-align:%s%s">%s</th>' % (align,ws,t)

def td(v, bold=False, color='#374151', align='left', bg=''):
    bs = ';background:%s'%bg if bg else ''
    fw = '700' if bold else '400'
    return '<td style="padding:7px 10px;font-size:11px;font-weight:%s;color:%s;border-bottom:1px solid #f0f2f5;text-align:%s;white-space:nowrap%s">%s</td>'%(fw,color,align,bs,v)

def badge(label, bg, text):
    return '<span style="background:%s;color:%s;border-radius:10px;padding:2px 9px;font-size:10px;font-weight:700">%s</span>'%(bg,text,label)

# ════════════════════════════════════════════════════════════════
# A) Summary statistics + normality table
# ════════════════════════════════════════════════════════════════
stat_rows = ''
for col in COLS:
    cs = col_stats[col]
    # normality badge
    normal = cs['p_shapiro'] > 0.05
    nb = badge('Normal','#dcfce7','#15803d') if normal else badge('Non-Normal','#fee2e2','#b91c1c')
    # skew badge
    sk = cs['skew']
    if   sk >  2:  sb = badge('Heavy Right-Skew','#fef3c7','#d97706')
    elif sk >  0.5:sb = badge('Right-Skew','#fef9c3','#ca8a04')
    elif sk < -2:  sb = badge('Heavy Left-Skew','#ede9fe','#7c3aed')
    elif sk < -0.5:sb = badge('Left-Skew','#f3e8ff','#9333ea')
    else:          sb = badge('Near-Normal','#dcfce7','#15803d')
    # outliers
    out_color = '#dc2626' if cs['n_outliers_mild']>20 else '#f97316' if cs['n_outliers_mild']>5 else '#16a34a'

    stat_rows += '<tr>%s%s%s%s%s%s%s%s%s%s%s%s%s</tr>' % (
        td(col, bold=True, color='#003087'),
        td(fmt_v(cs['mean']),  align='right'),
        td(fmt_v(cs['median']),align='right'),
        td(fmt_v(cs['std']),   align='right'),
        td(fmt_v(cs['min']),   align='right'),
        td(fmt_v(cs['max']),   align='right'),
        td('%.3f'%cs['skew'],  align='right'),
        td('%.2f'%cs['kurt'],  align='right'),
        td('p=%.4f'%cs['p_shapiro'],  align='center'),
        td('p=%.4f'%cs['p_dagostino'],align='center'),
        td(nb, align='center'),
        td(sb, align='center'),
        td('<span style="color:%s;font-weight:700">%d</span>'%(out_color,cs['n_outliers_mild']), align='center'),
    )

_hdr = ''.join([th(h, a) for h,a in [
    ('Column','left'),('Mean','right'),('Median','right'),('Std Dev','right'),
    ('Min','right'),('Max','right'),('Skew','right'),('Kurt','right'),
    ('Shapiro-Wilk','center'),("D'Agostino",'center'),
    ('Normality','center'),('Skew Shape','center'),('Outliers','center')
]])
stats_table = (
    '<div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">'
    '<div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;color:#1e3a5f">'
    '&#x1F4CB; Summary Statistics + Normality Tests'
    '<span style="font-size:11px;font-weight:400;color:#57606a;margin-left:8px">'
    'Shapiro-Wilk &middot; D\'Agostino-Pearson &middot; Skewness &middot; Kurtosis &middot; Outlier Count'
    '</span></div>'
    '<div style="overflow-x:auto">'
    '<table style="width:100%;border-collapse:collapse;min-width:1100px">'
    '<thead><tr style="background:#f7f8fa">' + _hdr + '</tr></thead>'
    '<tbody>' + stat_rows + '</tbody>'
    '</table></div></div>'
)

# ════════════════════════════════════════════════════════════════
# B) Per-column distribution cards (chart + mini stats)
# ════════════════════════════════════════════════════════════════
col_cards = ''
for col in COLS:
    cs    = col_stats[col]
    ckey  = 'col_%s' % col
    normal = cs['p_shapiro'] > 0.05
    nb = badge('Normal','#dcfce7','#15803d') if normal else badge('Non-Normal','#fee2e2','#b91c1c')

    pills = ''.join(['<div style="text-align:center;padding:5px 10px;background:#f7f8fa;border-radius:7px">'
                     '<div style="font-size:9px;color:#94a3b8;text-transform:uppercase;letter-spacing:.4px">%s</div>'
                     '<div style="font-size:12px;font-weight:700;color:#1e3a5f">%s</div></div>' % (l,v)
                     for l,v in [('Mean',fmt_v(cs['mean'])),('Median',fmt_v(cs['median'])),
                                  ('Skew','%.2f'%cs['skew']),('Kurt','%.1f'%cs['kurt']),
                                  ('Outliers (IQR)','%d'%cs['n_outliers_mild'])]])

    col_cards += '''
<div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="padding:10px 16px;border-bottom:1px solid #e5e7eb;display:flex;align-items:center;gap:12px">
    <span style="font-size:13px;font-weight:700;color:#1e3a5f">%s</span>
    %s
    <span style="font-size:11px;color:#57606a;margin-left:auto">SW p=%.4f &nbsp;·&nbsp; D\'A p=%.4f</span>
  </div>
  <div style="display:flex;flex-wrap:wrap;gap:8px;padding:10px 16px;border-bottom:1px solid #f0f2f5">%s</div>
  %s
</div>''' % (col, nb, cs['p_shapiro'], cs['p_dagostino'], pills, img(ckey))

# ════════════════════════════════════════════════════════════════
# C) Normality verdict summary
# ════════════════════════════════════════════════════════════════
normality_cards = ''
for col in COLS:
    cs = col_stats[col]
    normal = cs['p_shapiro'] > 0.05
    bg   = '#f0fdf4' if normal else '#fef2f2'
    bord = '#22c55e' if normal else '#ef4444'
    txt  = '#15803d' if normal else '#b91c1c'
    verdict = 'NORMAL' if normal else 'NON-NORMAL'
    sk_abs = abs(cs['skew'])
    action = ('No transformation needed' if normal else
              'Log transform recommended' if sk_abs > 2 else
              'Square-root transform may help')
    normality_cards += '''
<div style="background:%s;border:1px solid %s44;border-radius:10px;padding:12px 14px">
  <div style="font-size:11px;font-weight:700;color:#1e3a5f;margin-bottom:4px">%s</div>
  <div style="font-size:14px;font-weight:800;color:%s;margin-bottom:4px">%s</div>
  <div style="font-size:10px;color:#57606a">%s</div>
</div>''' % (bg, bord, col, txt, verdict, action)

# ════════════════════════════════════════════════════════════════
# D) Kruskal-Wallis table
# ════════════════════════════════════════════════════════════════
kw_rows = ''
for col, r in kw.items():
    sig_badge = badge('Significant ✓','#dcfce7','#15803d') if r['significant'] else badge('Not Significant','#f1f5f9','#475569')
    kw_rows += '<tr>%s%s%s%s</tr>' % (
        td(col, bold=True, color='#003087'),
        td('%.2f'%r['stat'], align='right'),
        td('%.4f'%r['p'], align='right',
           color='#dc2626' if r['p']<0.05 else '#374151'),
        td(sig_badge, align='center'),
    )

kw_note = 'Kruskal-Wallis H-test: non-parametric one-way ANOVA. H₀: all continent groups have same distribution. p &lt; 0.05 → reject H₀.'
kw_block = '''
<div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;color:#1e3a5f">
    🔬 Group Comparison — Kruskal-Wallis H-Test (across Continents)
    <div style="font-size:11px;font-weight:400;color:#57606a;margin-top:2px">%s</div>
  </div>
  <table style="width:100%%;border-collapse:collapse">
    <thead><tr style="background:#f7f8fa">%s</tr></thead>
    <tbody>%s</tbody>
  </table>
</div>''' % (kw_note, ''.join([th(h,a) for h,a in [('Column','left'),('H Statistic','right'),('p-value','right'),('Result','center')]]), kw_rows)

# ════════════════════════════════════════════════════════════════
# D) Categorical % table
# ════════════════════════════════════════════════════════════════
cat_rows = ''
_max_pct = max(cont_pct.values())
for cont in sorted(cont_counts.keys(), key=lambda x:-cont_counts[x]):
    n   = cont_counts[cont]
    pct = cont_pct[cont]
    col = CONT_COLORS.get(cont,'#888')
    bar_w = int(pct*100/_max_pct)
    dot   = '<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:{c};margin-right:5px"></span>{cont}'.format(c=col,cont=cont)
    bar   = '<div style="width:{w}%;background:{c};height:8px;border-radius:3px"></div>'.format(w=bar_w,c=col)
    pct_str = '%.1f%%' % pct
    cat_rows += ('<tr>' + td(dot, bold=True) + td(str(n), align='center') +
                 td(pct_str, align='center', bold=True) +
                 '<td style="padding:7px 10px;border-bottom:1px solid #f0f2f5;width:200px">' + bar + '</td></tr>')

tier_rows = ''
tier_colors = ['#dbeafe','#bfdbfe','#93c5fd','#60a5fa','#3b82f6','#1d4ed8']
for i,(tier,val) in enumerate(pop_tiers.items()):
    bc    = tier_colors[i % len(tier_colors)]
    bar_w = int(val['pct']*100/74)
    bar   = '<div style="width:{w}%;background:{c};height:8px;border-radius:3px"></div>'.format(w=bar_w,c=bc)
    pct_str = '%.1f%%' % val['pct']
    tier_rows += ('<tr>' + td(tier, bold=True, color='#1e3a5f') +
                  td(str(val['count']), align='center') +
                  td(pct_str, align='center', bold=True, color='#1d4ed8') +
                  '<td style="padding:7px 10px;border-bottom:1px solid #f0f2f5;width:200px">' + bar + '</td></tr>')

_cont_hdr  = ''.join([th(h,a) for h,a in [('Continent','left'),('Count','center'),('%','center'),('Bar','left')]])
_tier_hdr  = ''.join([th(h,a) for h,a in [('Tier','left'),('Count','center'),('%','center'),('Bar','left')]])
cat_block = (
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:24px">'
    '<div style="background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.1)">'
    '<div style="padding:10px 14px;border-bottom:1px solid #e5e7eb;font-size:12px;font-weight:700;color:#1e3a5f">&#x1F5FA; Continent &mdash; Categorical Distribution</div>'
    '<table style="width:100%;border-collapse:collapse"><thead><tr style="background:#f7f8fa">' + _cont_hdr + '</tr></thead>'
    '<tbody>' + cat_rows + '</tbody></table></div>'
    '<div style="background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.1)">'
    '<div style="padding:10px 14px;border-bottom:1px solid #e5e7eb;font-size:12px;font-weight:700;color:#1e3a5f">&#x1F4E6; Population Size Tier &mdash; Categorical Distribution</div>'
    '<table style="width:100%;border-collapse:collapse"><thead><tr style="background:#f7f8fa">' + _tier_hdr + '</tr></thead>'
    '<tbody>' + tier_rows + '</tbody></table></div></div>'
)

# ════════════════════════════════════════════════════════════════
# ASSEMBLE SECTION
# ════════════════════════════════════════════════════════════════
section_html = '''    <!-- ══════ SECTION: EDA ══════ -->
    <section id="eda">
      <h2>📈 Exploratory Data Analysis</h2>
      <div style="background:#fff;border-radius:10px;padding:14px 20px;margin-bottom:20px;
                  box-shadow:0 2px 8px rgba(0,0,0,.1);font-size:13px;color:#374151;line-height:1.75">
        Deep EDA covering <strong>distribution analysis</strong> (histogram + KDE + rug),
        <strong>box plots</strong>, <strong>Q-Q plots</strong>, <strong>normality tests</strong>
        (Shapiro-Wilk, D'Agostino-Pearson), <strong>skewness &amp; kurtosis</strong>,
        <strong>outlier maps</strong> (mild 1.5×IQR and extreme 3×IQR fences),
        <strong>power transformations</strong> (raw → log → sqrt → cbrt),
        <strong>categorical percentages</strong>, <strong>target distribution by group</strong>
        (violin + strip), <strong>group comparisons</strong> (Kruskal-Wallis H-test),
        and <strong>log-scale density overlays</strong>.
      </div>

      %(stats_table)s

      <div style="font-size:13px;font-weight:700;color:#fff;margin:4px 0 14px;border-left:3px solid #FFD700;padding-left:10px">
        🧪 Normality Verdict — Action per Column
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;margin-bottom:24px">
        %(normality_cards)s
      </div>

      <div style="font-size:13px;font-weight:700;color:#fff;margin:4px 0 14px;border-left:3px solid #FFD700;padding-left:10px">
        📊 Per-Column Distribution Analysis (Histogram + KDE · Box · Q-Q · Log Transform)
      </div>
      %(col_cards)s

      <div style="font-size:13px;font-weight:700;color:#fff;margin:4px 0 14px;border-left:3px solid #FFD700;padding-left:10px">
        🔴 Outlier Map — 1.5×IQR (orange) and 3×IQR (red) fences
      </div>
      <div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
        %(outlier_map)s
      </div>

      <div style="font-size:13px;font-weight:700;color:#fff;margin:4px 0 14px;border-left:3px solid #FFD700;padding-left:10px">
        ⚗️ Transformations — 2023 Population: Raw → Log → √ → ∛
      </div>
      <div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
        %(transforms)s
      </div>

      <div style="font-size:13px;font-weight:700;color:#fff;margin:4px 0 14px;border-left:3px solid #FFD700;padding-left:10px">
        🗂️ Categorical Column Distributions
      </div>
      <div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
        %(categorical)s
      </div>
      %(cat_block)s

      <div style="font-size:13px;font-weight:700;color:#fff;margin:4px 0 14px;border-left:3px solid #FFD700;padding-left:10px">
        🎯 Target Distribution — Population &amp; Growth Rate by Continent
      </div>
      <div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
        %(target_dist)s
      </div>

      <div style="font-size:13px;font-weight:700;color:#fff;margin:4px 0 14px;border-left:3px solid #FFD700;padding-left:10px">
        🔬 Group Comparisons — Mean by Continent
      </div>
      <div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
        %(group_comp)s
      </div>
      %(kw_block)s

      <div style="font-size:13px;font-weight:700;color:#fff;margin:4px 0 14px;border-left:3px solid #FFD700;padding-left:10px">
        📉 Log-Scale Density Plots — Raw KDE (blue) vs Log₁₀ KDE (orange)
      </div>
      <div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
        %(log_density)s
      </div>
    </section>''' % {
    'stats_table':     stats_table,
    'normality_cards': normality_cards,
    'col_cards':       col_cards,
    'outlier_map':     img('outlier_map'),
    'transforms':      img('transforms'),
    'categorical':     img('categorical'),
    'cat_block':       cat_block,
    'target_dist':     img('target_dist'),
    'group_comp':      img('group_comp'),
    'kw_block':        kw_block,
    'log_density':     img('log_density'),
}

# ── Inject ─────────────────────────────────────────────────────
with open('output/world_population_report.html', encoding='utf-8') as f:
    html = f.read()

html = html.replace(
    '<a class="nav-link" href="#features">⚙️ Feature Eng.</a>',
    '<a class="nav-link" href="#eda">📈 EDA</a>\n    <a class="nav-link" href="#features">⚙️ Feature Eng.</a>'
)

target = '    <!-- ══════ SECTION: Feature Engineering ══════ -->'
html = html.replace(target, section_html + '\n\n' + target)

with open('output/world_population_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('EDA section injected.')
print('File size: %d KB' % (len(html)//1024))
