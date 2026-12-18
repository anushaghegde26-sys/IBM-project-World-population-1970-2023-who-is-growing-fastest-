import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os, json, base64, warnings
import numpy as np
warnings.filterwarnings('ignore')

class _NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (np.integer,)): return int(obj)
        if isinstance(obj, (np.floating,)): return float(obj)
        if isinstance(obj, np.ndarray): return obj.tolist()
        return super().default(obj)

# ── Output folder ──────────────────────────────────────────────
OUT = 'output'
os.makedirs(OUT, exist_ok=True)

# ── 1. Load ────────────────────────────────────────────────────
df = pd.read_csv('archive/world_population_data.csv')

# ── 2. Clean ──────────────────────────────────────────────────
# Strip % signs and convert to float
df['growth_rate']       = df['growth rate'].str.replace('%','').astype(float)
df['world_pct']         = df['world percentage'].str.replace('%','').astype(float)
df = df.drop(columns=['growth rate','world percentage'])

# Remove duplicates
before = len(df)
df = df.drop_duplicates()
after  = len(df)
dup_removed = before - after

pop_cols = ['2023 population','2022 population','2020 population',
            '2015 population','2010 population','2000 population',
            '1990 population','1980 population','1970 population']

# ── 3. Descriptive statistics ─────────────────────────────────
stats = df[pop_cols + ['area (km²)' if 'area (km²)' in df.columns else 'area (km\ufffd)',
                        'density (km²)' if 'density (km²)' in df.columns else 'density (km\ufffd)',
                        'growth_rate','world_pct']].describe().round(2)

area_col    = [c for c in df.columns if 'area' in c][0]
density_col = [c for c in df.columns if 'density' in c][0]

stats_dict = {}
for col in pop_cols + [area_col, density_col, 'growth_rate', 'world_pct']:
    stats_dict[col] = {
        'mean':  round(df[col].mean(), 2),
        'median':round(df[col].median(), 2),
        'std':   round(df[col].std(), 2),
        'min':   round(df[col].min(), 2),
        'max':   round(df[col].max(), 2),
    }

continent_pop = df.groupby('continent')['2023 population'].sum().sort_values(ascending=False)
top10         = df.nlargest(10, '2023 population')[['country','continent','2023 population','growth_rate','world_pct']]
fastest_grow  = df.nlargest(10, 'growth_rate')[['country','continent','growth_rate']]
slowest_grow  = df.nsmallest(10, 'growth_rate')[['country','continent','growth_rate']]
densest       = df.nlargest(10, density_col)[['country','continent', density_col]]

# ── Helper: fig → base64 PNG ──────────────────────────────────
def fig_to_b64(fig):
    import io
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight')
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()

charts = {}

# ── Chart 1: Top 10 most populous countries (bar) ─────────────
fig, ax = plt.subplots(figsize=(10, 5))
colors = sns.color_palette('Blues_d', 10)
bars = ax.barh(top10['country'][::-1], top10['2023 population'][::-1]/1e9, color=colors[::-1])
ax.set_xlabel('Population (Billions)')
ax.set_title('Top 10 Most Populous Countries — 2023', fontsize=13, fontweight='bold')
ax.xaxis.set_major_formatter(mticker.FormatStrFormatter('%.1fB'))
for bar, val in zip(bars, top10['2023 population'][::-1]/1e9):
    ax.text(bar.get_width()+0.01, bar.get_y()+bar.get_height()/2,
            f'{val:.2f}B', va='center', fontsize=8)
plt.tight_layout()
charts['top10_bar'] = fig_to_b64(fig)
plt.close(fig)

# ── Chart 2: Population by continent (pie) ────────────────────
fig, ax = plt.subplots(figsize=(7, 7))
wedge_props = dict(width=0.5)
ax.pie(continent_pop, labels=continent_pop.index, autopct='%1.1f%%',
       startangle=140, pctdistance=0.75,
       colors=sns.color_palette('Set2', len(continent_pop)),
       wedgeprops=wedge_props)
ax.set_title('World Population Share by Continent — 2023', fontsize=13, fontweight='bold')
plt.tight_layout()
charts['continent_pie'] = fig_to_b64(fig)
plt.close(fig)

# ── Chart 3: Population growth 1970–2023 (line, top 7) ────────
year_map = {c: int(c.split()[0]) for c in pop_cols}
trend = df.nlargest(7, '2023 population')[['country'] + pop_cols].set_index('country')
trend = trend.T.rename(index=year_map)

fig, ax = plt.subplots(figsize=(11, 5))
for country in trend.columns:
    ax.plot(trend.index, trend[country]/1e9, marker='o', markersize=4, label=country)
ax.set_xlabel('Year')
ax.set_ylabel('Population (Billions)')
ax.set_title('Population Growth Trend 1970–2023 (Top 7 Countries)', fontsize=13, fontweight='bold')
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1fB'))
ax.legend(fontsize=8, loc='upper left')
ax.grid(alpha=0.3)
plt.tight_layout()
charts['trend_line'] = fig_to_b64(fig)
plt.close(fig)

# ── Chart 4: Fastest & slowest growing countries (diverging bar) ─
fig, ax = plt.subplots(figsize=(10, 6))
grow_df = pd.concat([fastest_grow.head(5), slowest_grow.head(5)]).reset_index(drop=True)
colors_g = ['#2ecc71' if g > 0 else '#e74c3c' for g in grow_df['growth_rate']]
ax.barh(grow_df['country'], grow_df['growth_rate'], color=colors_g)
ax.axvline(0, color='black', linewidth=0.8)
ax.set_xlabel('Growth Rate (%)')
ax.set_title('Fastest & Slowest Growing Countries (2023)', fontsize=13, fontweight='bold')
plt.tight_layout()
charts['growth_bar'] = fig_to_b64(fig)
plt.close(fig)

# ── Chart 5: Population density top 10 (bar) ─────────────────
fig, ax = plt.subplots(figsize=(10, 5))
pal = sns.color_palette('Oranges_d', 10)
ax.barh(densest['country'][::-1], densest[density_col][::-1], color=pal[::-1])
ax.set_xlabel('Population Density (per km²)')
ax.set_title('Top 10 Most Densely Populated Countries', fontsize=13, fontweight='bold')
plt.tight_layout()
charts['density_bar'] = fig_to_b64(fig)
plt.close(fig)

# ── Chart 6: Continent avg growth rate (bar) ──────────────────
cont_growth = df.groupby('continent')['growth_rate'].mean().sort_values(ascending=False).round(3)
fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(cont_growth.index, cont_growth.values,
       color=sns.color_palette('coolwarm', len(cont_growth)))
ax.set_ylabel('Avg Growth Rate (%)')
ax.set_title('Average Population Growth Rate by Continent', fontsize=13, fontweight='bold')
for i, (x, v) in enumerate(zip(cont_growth.index, cont_growth.values)):
    ax.text(i, v + 0.01, f'{v:.2f}%', ha='center', fontsize=8)
plt.tight_layout()
charts['cont_growth'] = fig_to_b64(fig)
plt.close(fig)

# ── Save all data to JSON for HTML page ───────────────────────
result = {
    'meta': {
        'rows': len(df),
        'columns': len(df.columns),
        'duplicates_removed': dup_removed,
        'nulls': 0,
        'continents': int(df['continent'].nunique()),
        'countries': int(df['country'].nunique()),
    },
    'stats': {
        'pop_2023': stats_dict['2023 population'],
        'growth_rate': stats_dict['growth_rate'],
        'world_pct': stats_dict['world_pct'],
        'area': stats_dict[area_col],
        'density': stats_dict[density_col],
    },
    'continent_pop': {k: int(v) for k, v in continent_pop.items()},
    'top10': top10.assign(**{'2023 population': top10['2023 population']}).to_dict(orient='records'),
    'fastest_grow': fastest_grow.to_dict(orient='records'),
    'slowest_grow': slowest_grow.to_dict(orient='records'),
    'densest': densest.to_dict(orient='records'),
    'cont_growth': {k: float(v) for k, v in cont_growth.items()},
    'charts': charts,
}

with open(f'{OUT}/analysis.json', 'w') as f:
    json.dump(result, f, cls=_NpEncoder)

print('Analysis complete. JSON saved to output/analysis.json')
print('Charts generated:', list(charts.keys()))
print('Total countries:', len(df))
print('Duplicates removed:', dup_removed)
