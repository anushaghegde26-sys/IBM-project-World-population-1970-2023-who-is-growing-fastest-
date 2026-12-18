"""
Full EDA computations — saves all chart b64 and stats to output/eda_data.json
"""
import pandas as pd, numpy as np, base64, io, json, warnings
warnings.filterwarnings('ignore')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from scipy import stats
from scipy.stats import shapiro, normaltest, skew, kurtosis, kstest

# ── Load & clean ──────────────────────────────────────────────
df = pd.read_csv('archive/world_population_data.csv', encoding='latin-1')
df['growth_rate'] = df['growth rate'].str.replace('%','').astype(float)
df['world_pct']   = df['world percentage'].str.replace('%','').astype(float)
df = df.drop(columns=['growth rate','world percentage'])
area_col    = [c for c in df.columns if 'area'    in c][0]
density_col = [c for c in df.columns if 'density' in c][0]
df = df.rename(columns={area_col:'area_km2', density_col:'density_km2'})

# derived
df['pop_growth_pct']  = ((df['2023 population'] - df['1970 population']) / df['1970 population'] * 100).round(2)
df['log_pop_2023']    = np.log10(df['2023 population'])
df['log_area']        = np.log10(df['area_km2'])
df['log_density']     = np.log10(df['density_km2'].replace(0, np.nan))
df['log_pop_growth']  = np.log10(df['pop_growth_pct'].clip(lower=0.01))

NUM_COLS = ['2023 population','area_km2','density_km2','growth_rate',
            'world_pct','pop_growth_pct']
LOG_COLS = ['log_pop_2023','log_area','log_density','log_pop_growth']
CAT_COLS = ['continent']

TARGET = '2023 population'  # "target" variable for group comparisons

def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()

PALETTE = ['#3b82f6','#f97316','#8b5cf6','#10b981','#f43f5e','#eab308']

charts = {}
stats_out = {}

# ════════════════════════════════════════════════════════════════
# 1. PER-COLUMN: hist + KDE + rug, box, Q-Q, log transform
# ════════════════════════════════════════════════════════════════
col_stats = {}
for col in NUM_COLS:
    d = df[col].dropna()
    sk   = float(skew(d))
    ku   = float(kurtosis(d))
    # Shapiro-Wilk (n≤5000)
    _, p_sw  = shapiro(d)
    # D'Agostino-Pearson
    _, p_dp  = normaltest(d)
    # Kolmogorov-Smirnov vs normal
    d_norm = (d - d.mean())/d.std()
    ks_stat, p_ks = kstest(d_norm, 'norm')

    q1,q3 = d.quantile(.25), d.quantile(.75)
    iqr   = q3-q1
    n_out = int(((d < q1-1.5*iqr)|(d > q3+1.5*iqr)).sum())
    n_ext = int(((d < q1-3*iqr)  |(d > q3+3*iqr)  ).sum())

    col_stats[col] = {
        'mean': float(d.mean()), 'median': float(d.median()), 'std': float(d.std()),
        'min': float(d.min()), 'max': float(d.max()),
        'q1': float(q1), 'q3': float(q3), 'iqr': float(iqr),
        'skew': round(sk,3), 'kurt': round(ku,3),
        'p_shapiro': round(float(p_sw),4), 'p_dagostino': round(float(p_dp),4), 'p_ks': round(float(p_ks),4),
        'normal_sw': p_sw > 0.05, 'normal_dp': p_dp > 0.05,
        'n_outliers_mild': n_out, 'n_outliers_extreme': n_ext,
        'n': int(len(d)),
    }

    color = PALETTE[NUM_COLS.index(col) % len(PALETTE)]

    # -- Chart A: 2×2 panel per column (hist+KDE | box | Q-Q | log hist)
    fig, axes = plt.subplots(1, 4, figsize=(14, 3))
    fig.suptitle(col, fontsize=11, fontweight='bold', color='#1e3a5f', y=1.02)

    # Hist + KDE
    axes[0].hist(d, bins=30, color=color, alpha=0.65, edgecolor='white', density=True)
    try:
        kde = stats.gaussian_kde(d)
        xr  = np.linspace(d.min(), d.max(), 300)
        axes[0].plot(xr, kde(xr), color='#1f2328', linewidth=1.5, label='KDE')
    except: pass
    axes[0].axvline(d.mean(),   color='#dc2626', linestyle='--', lw=1.2, label='Mean')
    axes[0].axvline(d.median(), color='#003087', linestyle='-',  lw=1.2, label='Median')
    axes[0].set_title('Histogram + KDE', fontsize=8, color='#374151')
    axes[0].legend(fontsize=6); axes[0].tick_params(labelsize=7)
    axes[0].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: '%.0fB'%(x/1e9) if abs(x)>=1e9 else '%.0fM'%(x/1e6) if abs(x)>=1e6 else '%.0fK'%(x/1e3) if abs(x)>=1e3 else '%.1f'%x))
    axes[0].spines[['top','right']].set_visible(False)

    # Box plot
    bp = axes[1].boxplot(d, patch_artist=True, orientation='horizontal',
                         medianprops=dict(color='#dc2626',linewidth=2),
                         boxprops=dict(facecolor=color,alpha=0.6),
                         flierprops=dict(marker='o',markersize=3,color=color,alpha=0.5))
    axes[1].set_title('Box Plot', fontsize=8, color='#374151')
    axes[1].set_yticks([]); axes[1].tick_params(labelsize=7)
    axes[1].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: '%.1fB'%(x/1e9) if abs(x)>=1e9 else '%.0fM'%(x/1e6) if abs(x)>=1e6 else '%.0fK'%(x/1e3) if abs(x)>=1e3 else '%.1f'%x))
    axes[1].spines[['top','right','left']].set_visible(False)

    # Q-Q plot
    (osm, osr), (slope, intercept, r) = stats.probplot(d, dist='norm')
    axes[2].scatter(osm, osr, color=color, s=12, alpha=0.6)
    xl = np.array([min(osm), max(osm)])
    axes[2].plot(xl, slope*xl+intercept, color='#1f2328', lw=1.5, linestyle='--')
    axes[2].set_title('Q-Q Plot (r=%.3f)'%r, fontsize=8, color='#374151')
    axes[2].set_xlabel('Theoretical quantiles', fontsize=7)
    axes[2].set_ylabel('Sample quantiles', fontsize=7)
    axes[2].tick_params(labelsize=7)
    axes[2].spines[['top','right']].set_visible(False)

    # Log-transformed histogram
    d_pos = d[d > 0]
    if len(d_pos) > 0:
        log_d = np.log10(d_pos)
        axes[3].hist(log_d, bins=25, color=color, alpha=0.65, edgecolor='white', density=True)
        try:
            kde2 = stats.gaussian_kde(log_d)
            xr2  = np.linspace(log_d.min(), log_d.max(), 300)
            axes[3].plot(xr2, kde2(xr2), color='#1f2328', linewidth=1.5)
        except: pass
        axes[3].set_title('Log₁₀ Transform + KDE', fontsize=8, color='#374151')
        axes[3].set_xlabel('log₁₀(value)', fontsize=7)
        axes[3].tick_params(labelsize=7)
        axes[3].spines[['top','right']].set_visible(False)

    plt.tight_layout(pad=0.5)
    charts[f'col_{col}'] = fig_to_b64(fig)
    plt.close(fig)

stats_out['col_stats'] = col_stats
print('Column charts done.')

# ════════════════════════════════════════════════════════════════
# 2. NORMALITY SUMMARY TABLE DATA
# ════════════════════════════════════════════════════════════════
# Already in col_stats

# ════════════════════════════════════════════════════════════════
# 3. OUTLIER ANALYSIS — full scatter with IQR and 3×IQR fences
# ════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 3, figsize=(14, 7))
axes = axes.flatten()
for i, col in enumerate(NUM_COLS):
    d  = df[col].dropna()
    q1,q3 = d.quantile(.25), d.quantile(.75)
    iqr   = q3-q1
    lo1, hi1 = q1-1.5*iqr, q3+1.5*iqr
    lo3, hi3 = q1-3*iqr,   q3+3*iqr
    ax = axes[i]
    # all points
    is_mild    = (d < lo1) | (d > hi1)
    is_extreme = (d < lo3) | (d > hi3)
    ax.scatter(range(len(d)), d, s=14, alpha=0.5,
               c=['#ef4444' if e else '#f97316' if m else '#3b82f6'
                  for e,m in zip(is_extreme, is_mild)], edgecolors='none')
    ax.axhline(hi1, color='#f97316', linestyle='--', lw=1, alpha=0.8, label='1.5×IQR')
    ax.axhline(lo1, color='#f97316', linestyle='--', lw=1, alpha=0.8)
    ax.axhline(hi3, color='#ef4444', linestyle=':',  lw=1, alpha=0.8, label='3×IQR')
    ax.axhline(lo3, color='#ef4444', linestyle=':',  lw=1, alpha=0.8)
    ax.set_title(col, fontsize=8, fontweight='bold', color='#1e3a5f')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: '%.1fB'%(x/1e9) if abs(x)>=1e9 else '%.0fM'%(x/1e6) if abs(x)>=1e6 else '%.0fK'%(x/1e3) if abs(x)>=1e3 else '%.1f'%x))
    ax.tick_params(labelsize=7)
    ax.legend(fontsize=6)
    ax.spines[['top','right']].set_visible(False)
    ax.set_xlabel('Row index', fontsize=7)

plt.suptitle('Outlier Map — Blue=Normal · Orange=Mild · Red=Extreme', fontsize=10, fontweight='bold', color='#1e3a5f', y=1.01)
plt.tight_layout(pad=0.6)
charts['outlier_map'] = fig_to_b64(fig)
plt.close(fig)
print('Outlier chart done.')

# ════════════════════════════════════════════════════════════════
# 4. TRANSFORMATIONS — raw vs log vs sqrt vs cbrt (pop 2023)
# ════════════════════════════════════════════════════════════════
d = df['2023 population'].dropna()
fig, axes = plt.subplots(1, 4, figsize=(14, 3.5))
transforms = [
    ('Raw',          d,               '#3b82f6'),
    ('Log₁₀',        np.log10(d),     '#f97316'),
    ('Square Root',  np.sqrt(d),      '#8b5cf6'),
    ('Cube Root',    np.cbrt(d),      '#10b981'),
]
for ax, (title, td_, color) in zip(axes, transforms):
    ax.hist(td_, bins=30, color=color, alpha=0.72, edgecolor='white', density=True)
    try:
        kde = stats.gaussian_kde(td_)
        xr  = np.linspace(td_.min(), td_.max(), 300)
        ax.plot(xr, kde(xr), color='#1f2328', lw=1.5)
    except: pass
    sk_t = skew(td_)
    ax.set_title('%s  (skew=%.2f)' % (title, sk_t), fontsize=9, fontweight='bold', color='#1e3a5f')
    ax.tick_params(labelsize=7)
    ax.spines[['top','right']].set_visible(False)
    # normality
    _, p = shapiro(td_)
    ax.text(0.98, 0.95, 'SW p=%.3f\n%s' % (p, 'Normal' if p>0.05 else 'Non-Normal'),
            transform=ax.transAxes, fontsize=6.5, va='top', ha='right',
            color='#16a34a' if p>0.05 else '#dc2626',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
plt.suptitle('2023 Population — Raw vs Transformations', fontsize=10, fontweight='bold', color='#1e3a5f', y=1.02)
plt.tight_layout(pad=0.5)
charts['transforms'] = fig_to_b64(fig)
plt.close(fig)
print('Transformation chart done.')

# ════════════════════════════════════════════════════════════════
# 5. CATEGORICAL — continent bar + pie + % table
# ════════════════════════════════════════════════════════════════
cont_counts = df['continent'].value_counts()
fig, axes = plt.subplots(1, 2, figsize=(11, 4))

# Bar
axes[0].barh(cont_counts.index[::-1], cont_counts.values[::-1],
             color=PALETTE[:len(cont_counts)], alpha=0.85)
for i,(v,k) in enumerate(zip(cont_counts.values[::-1], cont_counts.index[::-1])):
    axes[0].text(v+0.3, i, '%d (%.0f%%)' % (v, v/234*100), va='center', fontsize=8.5)
axes[0].set_xlabel('Number of Countries')
axes[0].set_title('Countries per Continent', fontsize=10, fontweight='bold', color='#1e3a5f')
axes[0].spines[['top','right']].set_visible(False)
axes[0].set_xlim(0, 75)

# Pie
axes[1].pie(cont_counts.values, labels=cont_counts.index, autopct='%1.1f%%',
            colors=PALETTE[:len(cont_counts)], startangle=140,
            wedgeprops=dict(width=0.5), pctdistance=0.75)
axes[1].set_title('Continent Share of Countries', fontsize=10, fontweight='bold', color='#1e3a5f')

plt.tight_layout()
charts['categorical'] = fig_to_b64(fig)
plt.close(fig)

# Pop tier % for categorical percentages
pop_tiers_pct = {}
df['pop_tier'] = pd.cut(df['2023 population'],
    bins=[0,1e6,10e6,50e6,100e6,500e6,float('inf')],
    labels=['Micro (<1M)','Small (1–10M)','Medium (10–50M)','Large (50–100M)','Very Large (100–500M)','Giant (>500M)'],
    right=True)
tier_df = df['pop_tier'].value_counts().sort_index()
for k,v in tier_df.items(): pop_tiers_pct[str(k)] = {'count':int(v),'pct':round(v/234*100,1)}
stats_out['pop_tiers'] = pop_tiers_pct
stats_out['cont_counts'] = {k:int(v) for k,v in cont_counts.items()}
stats_out['cont_pct'] = {k:round(v/234*100,1) for k,v in cont_counts.items()}
print('Categorical chart done.')

# ════════════════════════════════════════════════════════════════
# 6. TARGET DISTRIBUTION — 2023 pop by continent (violin + strip)
# ════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Log-scale violin
df['log_pop'] = np.log10(df['2023 population'])
cont_order = df.groupby('continent')['log_pop'].median().sort_values(ascending=False).index

sns.violinplot(data=df, x='continent', y='log_pop', order=cont_order,
               palette=PALETTE[:6], inner='quartile', ax=axes[0])
sns.stripplot(data=df, x='continent', y='log_pop', order=cont_order,
              color='#1f2328', size=3, alpha=0.4, jitter=True, ax=axes[0])
axes[0].set_title('2023 Population by Continent (log₁₀ scale)', fontsize=10, fontweight='bold', color='#1e3a5f')
axes[0].set_xlabel('')
axes[0].set_ylabel('log₁₀(Population)', fontsize=9)
axes[0].tick_params(axis='x', rotation=25, labelsize=8)
axes[0].spines[['top','right']].set_visible(False)

# Growth rate by continent (box + jitter)
sns.boxplot(data=df, x='continent', y='growth_rate', order=cont_order,
            palette=PALETTE[:6], linewidth=1.2, ax=axes[1])
sns.stripplot(data=df, x='continent', y='growth_rate', order=cont_order,
              color='#374151', size=3, alpha=0.35, jitter=True, ax=axes[1])
axes[1].set_title('Growth Rate by Continent', fontsize=10, fontweight='bold', color='#1e3a5f')
axes[1].set_xlabel('')
axes[1].set_ylabel('Growth Rate (%)', fontsize=9)
axes[1].tick_params(axis='x', rotation=25, labelsize=8)
axes[1].axhline(0, color='#dc2626', linestyle='--', lw=1, alpha=0.6)
axes[1].spines[['top','right']].set_visible(False)

plt.tight_layout()
charts['target_dist'] = fig_to_b64(fig)
plt.close(fig)
print('Target distribution chart done.')

# ════════════════════════════════════════════════════════════════
# 7. GROUP COMPARISONS — continent means (pop, growth, density)
# ════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 3, figsize=(14, 4))
metrics = [
    ('2023 population', 'Mean Population 2023', lambda x: '%.1fM'%(x/1e6)),
    ('growth_rate',     'Mean Growth Rate (%)',  lambda x: '%.2f%%'%x),
    ('density_km2',     'Mean Density /km²',     lambda x: '%.0f'%x),
]
for ax, (col, title, fmt) in zip(axes, metrics):
    means = df.groupby('continent')[col].mean().sort_values(ascending=False)
    colors_g = [PALETTE[i%len(PALETTE)] for i in range(len(means))]
    bars = ax.bar(means.index, means.values, color=colors_g, alpha=0.85, edgecolor='white')
    for bar, val in zip(bars, means.values):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()*1.01,
                fmt(val), ha='center', va='bottom', fontsize=7.5, fontweight='600')
    ax.set_title(title, fontsize=9, fontweight='bold', color='#1e3a5f')
    ax.tick_params(axis='x', rotation=30, labelsize=7.5)
    ax.tick_params(axis='y', labelsize=7)
    ax.spines[['top','right']].set_visible(False)
    ax.set_xlabel('')

plt.suptitle('Group Comparisons by Continent', fontsize=11, fontweight='bold', color='#1e3a5f', y=1.02)
plt.tight_layout(pad=0.6)
charts['group_comp'] = fig_to_b64(fig)
plt.close(fig)
print('Group comparison chart done.')

# ════════════════════════════════════════════════════════════════
# 8. LOG-SCALE DENSITY — KDE overlay, all numeric cols
# ════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 3, figsize=(14, 7))
axes = axes.flatten()
for i, col in enumerate(NUM_COLS):
    d = df[col].dropna()
    d_pos = d[d > 0]
    ax = axes[i]
    # Raw KDE (normal scale)
    try:
        kde_raw = stats.gaussian_kde(d)
        xr = np.linspace(d.min(), d.max(), 300)
        ax.plot(xr, kde_raw(xr), color='#3b82f6', lw=1.5, label='Raw', alpha=0.8)
        ax.fill_between(xr, kde_raw(xr), alpha=0.1, color='#3b82f6')
    except: pass
    # Log-scale KDE (secondary axis in log x)
    if len(d_pos) > 1:
        try:
            log_d = np.log10(d_pos)
            kde_log = stats.gaussian_kde(log_d)
            xl = np.linspace(log_d.min(), log_d.max(), 300)
            ax2 = ax.twinx()
            ax2.plot(10**xl, kde_log(xl), color='#f97316', lw=1.5, label='Log KDE', alpha=0.8)
            ax2.set_ylabel('Log density', fontsize=7, color='#f97316')
            ax2.tick_params(axis='y', labelsize=6, labelcolor='#f97316')
            ax2.set_yscale('log')
            ax2.spines[['top']].set_visible(False)
        except: pass
    ax.set_xscale('symlog')
    ax.set_title(col, fontsize=9, fontweight='bold', color='#1e3a5f')
    ax.set_ylabel('Density', fontsize=7)
    ax.tick_params(labelsize=7)
    ax.spines[['top','right']].set_visible(False)
    ax.legend(fontsize=6, loc='upper right')

plt.suptitle('Log-Scale Density Plots — Raw KDE (blue) vs Log₁₀ KDE (orange)', fontsize=10, fontweight='bold', color='#1e3a5f', y=1.01)
plt.tight_layout(pad=0.6)
charts['log_density'] = fig_to_b64(fig)
plt.close(fig)
print('Log-scale density chart done.')

# ════════════════════════════════════════════════════════════════
# 9. KRUSKAL-WALLIS GROUP COMPARISON (non-parametric ANOVA)
# ════════════════════════════════════════════════════════════════
from scipy.stats import kruskal, mannwhitneyu
kw_results = {}
for col in ['2023 population','growth_rate','density_km2']:
    groups = [df[df['continent']==c][col].dropna().values for c in df['continent'].unique()]
    groups = [g for g in groups if len(g) > 0]
    stat, p = kruskal(*groups)
    kw_results[col] = {'stat': round(float(stat),2), 'p': round(float(p),4), 'significant': p < 0.05}
stats_out['kruskal_wallis'] = kw_results

# ════════════════════════════════════════════════════════════════
# SAVE
# ════════════════════════════════════════════════════════════════
class NpEnc(json.JSONEncoder):
    def default(self,o):
        if isinstance(o,(np.integer,)): return int(o)
        if isinstance(o,(np.floating,)): return float(o)
        if isinstance(o, (np.bool_,)): return bool(o)
        return super().default(o)

with open('output/eda_data.json','w') as f:
    json.dump({'stats': stats_out, 'charts': charts}, f, cls=NpEnc)

print('All done. Saved to output/eda_data.json')
print('Charts:', list(charts.keys()))
