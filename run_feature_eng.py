"""
Full feature engineering pipeline — computes everything and prints results
for use in the HTML section builder.
"""
import pandas as pd, numpy as np

# ── Load & clean ──────────────────────────────────────────────
df = pd.read_csv('archive/world_population_data.csv', encoding='latin-1')
df['growth_rate'] = df['growth rate'].str.replace('%','').astype(float)
df['world_pct']   = df['world percentage'].str.replace('%','').astype(float)
df = df.drop(columns=['growth rate','world percentage'])
area_col    = [c for c in df.columns if 'area'    in c][0]
density_col = [c for c in df.columns if 'density' in c][0]
df = df.rename(columns={area_col:'area_km2', density_col:'density_km2'})

pop_sorted = sorted([c for c in df.columns if 'population' in c], key=lambda x: int(x.split()[0]))

# ══════════════════════════════════════════════════════════════
# A) DERIVED COLUMNS
# ══════════════════════════════════════════════════════════════
# A1 - 53-year absolute growth
df['pop_growth_abs']   = df['2023 population'] - df['1970 population']
# A2 - 53-year % growth
df['pop_growth_pct']   = ((df['2023 population'] - df['1970 population']) / df['1970 population'] * 100).round(2)
# A3 - 1-year change 2022->2023
df['pop_change_1yr']   = df['2023 population'] - df['2022 population']
# A4 - population per km2 recalculated (float, not int)
df['density_exact']    = (df['2023 population'] / df['area_km2']).round(2)
# A5 - log population (useful for visualisation)
df['log_pop_2023']     = np.log10(df['2023 population']).round(4)
# A6 - population share (recalculated fresh)
df['world_share_pct']  = (df['2023 population'] / df['2023 population'].sum() * 100).round(4)
# A7 - decade growth 2010->2020
df['decade_growth_pct']= ((df['2020 population'] - df['2010 population']) / df['2010 population'] * 100).round(2)

print('=== DERIVED COLUMNS (sample) ===')
print(df[['country','2023 population','1970 population','pop_growth_abs','pop_growth_pct',
          'pop_change_1yr','density_exact','log_pop_2023','world_share_pct','decade_growth_pct']].head(10).to_string())

# ══════════════════════════════════════════════════════════════
# B) NUMERIC BINS
# ══════════════════════════════════════════════════════════════
# B1 - Population size tier
df['pop_tier'] = pd.cut(df['2023 population'],
    bins=[0, 1e6, 10e6, 50e6, 100e6, 500e6, float('inf')],
    labels=['Micro (<1M)', 'Small (1–10M)', 'Medium (10–50M)',
            'Large (50–100M)', 'Very Large (100–500M)', 'Giant (>500M)'],
    right=True)

# B2 - Density tier
df['density_tier'] = pd.cut(df['density_km2'],
    bins=[-1, 10, 50, 150, 500, float('inf')],
    labels=['Very Sparse (<10)', 'Sparse (10–50)', 'Moderate (50–150)',
            'Dense (150–500)', 'Very Dense (>500)'])

# B3 - Growth tier
df['growth_tier'] = pd.cut(df['growth_rate'],
    bins=[-float('inf'), -1, 0, 1, 2, float('inf')],
    labels=['Declining (<-1%)', 'Shrinking (-1–0%)', 'Slow (0–1%)',
            'Moderate (1–2%)', 'Fast (>2%)'])

# B4 - 53-year growth quartile
df['growth53_quartile'] = pd.qcut(df['pop_growth_pct'], q=4,
    labels=['Q1 Lowest', 'Q2 Low-Mid', 'Q3 High-Mid', 'Q4 Highest'])

print('\n=== POP TIER COUNTS ===')
print(df['pop_tier'].value_counts().sort_index().to_string())
print('\n=== DENSITY TIER COUNTS ===')
print(df['density_tier'].value_counts().sort_index().to_string())
print('\n=== GROWTH TIER COUNTS ===')
print(df['growth_tier'].value_counts().sort_index().to_string())

# ══════════════════════════════════════════════════════════════
# C) GROUPBY SUMMARIES
# ══════════════════════════════════════════════════════════════
print('\n=== GROUPBY: Continent — pop 2023 count/mean/median/sum ===')
cont_grp = df.groupby('continent').agg(
    countries       = ('country',          'count'),
    total_pop_2023  = ('2023 population',  'sum'),
    mean_pop_2023   = ('2023 population',  'mean'),
    median_pop_2023 = ('2023 population',  'median'),
    mean_growth_rate= ('growth_rate',      'mean'),
    median_growth   = ('growth_rate',      'median'),
    total_area_km2  = ('area_km2',         'sum'),
    mean_density    = ('density_km2',      'mean'),
    total_growth_abs= ('pop_growth_abs',   'sum'),
).round(2)
print(cont_grp.to_string())

print('\n=== GROUPBY: Pop Tier — counts ===')
print(df.groupby('pop_tier', observed=True).agg(
    countries=('country','count'),
    mean_growth=('growth_rate','mean'),
    total_pop=('2023 population','sum')
).round(2).to_string())

print('\n=== GROUPBY: Growth Tier × Continent — count ===')
print(df.groupby(['continent','growth_tier'], observed=True).size().unstack(fill_value=0).to_string())

# ══════════════════════════════════════════════════════════════
# D) PIVOT TABLE — continent × year (sum of population)
# ══════════════════════════════════════════════════════════════
id_vars = ['rank','cca3','country','continent','area_km2','density_km2','growth_rate','world_pct',
           'pop_growth_abs','pop_growth_pct','pop_change_1yr','density_exact','log_pop_2023',
           'world_share_pct','decade_growth_pct','pop_tier','density_tier','growth_tier','growth53_quartile']
df_melt = df.melt(id_vars=id_vars, value_vars=pop_sorted, var_name='year_col', value_name='population')
df_melt['year'] = df_melt['year_col'].str.extract(r'(\d{4})').astype(int)
df_melt = df_melt.drop(columns='year_col').sort_values(['rank','year']).reset_index(drop=True)

pivot_cont = pd.pivot_table(df_melt, values='population', index='continent', columns='year', aggfunc='sum')
print('\n=== PIVOT: Continent × Year (sum pop) ===')
print(pivot_cont.to_string())

pivot_tier = pd.pivot_table(df, values='2023 population', index='pop_tier', columns='continent',
                            aggfunc='sum', observed=True, fill_value=0)
print('\n=== PIVOT: Pop Tier × Continent (sum 2023 pop) ===')
print(pivot_tier.to_string())

# ══════════════════════════════════════════════════════════════
# E) YEARLY CONTINENT TOTALS
# ══════════════════════════════════════════════════════════════
yearly_cont = df_melt.groupby(['continent','year'])['population'].sum().reset_index()
yearly_cont['share_pct'] = (yearly_cont.groupby('year')['population'].transform(lambda x: x/x.sum()*100)).round(2)
print('\n=== YEARLY CONTINENT TOTALS (sample) ===')
print(yearly_cont[yearly_cont['continent']=='Africa'].to_string())

# ══════════════════════════════════════════════════════════════
# F) DENSITY RANKINGS
# ══════════════════════════════════════════════════════════════
df['density_rank']       = df['density_km2'].rank(ascending=False, method='min').astype(int)
df['pop_rank_within_cont'] = df.groupby('continent')['2023 population'].rank(ascending=False, method='min').astype(int)
df['growth53_rank']      = df['pop_growth_pct'].rank(ascending=False, method='min').astype(int)

print('\n=== TOP 10 BY 53-YEAR GROWTH ===')
print(df.nlargest(10,'pop_growth_pct')[['country','continent','1970 population','2023 population','pop_growth_pct','growth53_rank']].to_string())
print('\n=== TOP 10 BY DENSITY ===')
print(df.nlargest(10,'density_km2')[['country','continent','density_km2','density_rank','2023 population']].to_string())
print('\n=== BOTTOM 10 (DECLINING) ===')
print(df.nsmallest(10,'pop_growth_pct')[['country','continent','pop_growth_pct','pop_change_1yr']].to_string())

# ══════════════════════════════════════════════════════════════
# G) JOIN — enrich with continent metadata
# ══════════════════════════════════════════════════════════════
cont_meta = pd.DataFrame({
    'continent':  ['Africa','Asia','Europe','North America','Oceania','South America'],
    'area_km2_cont': [30370000, 44614000, 10530000, 24709000, 8526000, 17840000],
    'un_region':  ['Sub-Saharan/N.Africa','Asia-Pacific','Europe','Americas','Oceania','Americas'],
    'dev_status': ['Developing','Mixed','Developed','Mixed','Mixed','Developing'],
})
df_enriched = df.merge(cont_meta, on='continent', how='left')
print('\n=== ENRICHED JOIN (sample) ===')
print(df_enriched[['country','continent','un_region','dev_status','2023 population']].head(10).to_string())

# ══════════════════════════════════════════════════════════════
# H) SAVE PARQUET
# ══════════════════════════════════════════════════════════════
import os
os.makedirs('output', exist_ok=True)
df_enriched.to_parquet('output/world_population_final.parquet', index=False)
df_melt.to_parquet('output/world_population_long.parquet', index=False)
print('\nSaved: output/world_population_final.parquet (%d rows × %d cols)' % df_enriched.shape)
print('Saved: output/world_population_long.parquet  (%d rows × %d cols)' % df_melt.shape)

# ── Save summary JSON for HTML builder ───────────────────────
import json

class NpEnc(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, (np.integer,)): return int(o)
        if isinstance(o, (np.floating,)): return float(o)
        if hasattr(o,'item'): return o.item()
        return super().default(o)

summary = {
    'derived_cols': {
        'pop_growth_abs':   int(df['pop_growth_abs'].describe().to_dict()['50%']),
        'pop_growth_pct':   float(df['pop_growth_pct'].describe().to_dict()['50%']),
        'pop_change_1yr':   int(df['pop_change_1yr'].describe().to_dict()['50%']),
        'density_exact':    float(df['density_exact'].describe().to_dict()['50%']),
        'top_53yr_growth':  df.nlargest(1,'pop_growth_pct')[['country','pop_growth_pct']].to_dict(orient='records')[0],
        'bottom_53yr_growth': df.nsmallest(1,'pop_growth_pct')[['country','pop_growth_pct']].to_dict(orient='records')[0],
    },
    'bins': {
        'pop_tier':      df['pop_tier'].value_counts().sort_index().astype(int).to_dict(),
        'density_tier':  df['density_tier'].value_counts().sort_index().astype(int).to_dict(),
        'growth_tier':   df['growth_tier'].value_counts().sort_index().astype(int).to_dict(),
    },
    'cont_grp': cont_grp.reset_index().to_dict(orient='records'),
    'pivot_cont_year': {str(k):{str(yr):int(v) for yr,v in row.items()} for k,row in pivot_cont.to_dict(orient='index').items()},
    'yearly_cont': yearly_cont.to_dict(orient='records'),
    'top10_53yr': df.nlargest(10,'pop_growth_pct')[['country','continent','1970 population','2023 population','pop_growth_pct']].to_dict(orient='records'),
    'top10_density': df.nlargest(10,'density_km2')[['country','continent','density_km2']].to_dict(orient='records'),
    'bottom10_growth': df.nsmallest(10,'pop_growth_pct')[['country','continent','pop_growth_pct','pop_change_1yr']].to_dict(orient='records'),
    'enriched_sample': df_enriched[['country','continent','un_region','dev_status','2023 population','pop_growth_pct']].head(20).to_dict(orient='records'),
    'parquet_wide': {'rows': int(df_enriched.shape[0]), 'cols': int(df_enriched.shape[1])},
    'parquet_long': {'rows': int(df_melt.shape[0]),     'cols': int(df_melt.shape[1])},
    'growth_tier_cont': df.groupby(['continent','growth_tier'],observed=True).size().reset_index(name='count').to_dict(orient='records'),
    'pop_tier_counts': df['pop_tier'].value_counts().sort_index().astype(int).to_dict(),
}

with open('output/feature_eng_summary.json','w') as f:
    json.dump(summary, f, cls=NpEnc)
print('Saved: output/feature_eng_summary.json')
