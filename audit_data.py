import pandas as pd, numpy as np

df = pd.read_csv('archive/world_population_data.csv', encoding='latin-1')

print('=== RAW COLUMN NAMES ===')
for c in df.columns: print(repr(c))

print('\n=== DTYPES ===')
print(df.dtypes.to_string())

area_col    = [c for c in df.columns if 'area'    in c][0]
density_col = [c for c in df.columns if 'density' in c][0]

print('\n=== PERCENTAGE COLUMNS (sample) ===')
print('growth rate:', df['growth rate'].head(5).tolist())
print('world percentage:', df['world percentage'].head(5).tolist())

print('\n=== POPULATION RANGES ===')
pop_cols = [c for c in df.columns if 'population' in c]
pop_sorted = sorted(pop_cols, key=lambda x: int(x.split()[0]))
for c in pop_sorted:
    print('  %s: min=%d  max=%d  zeros=%d  neg=%d' % (
        c, df[c].min(), df[c].max(), (df[c]==0).sum(), (df[c]<0).sum()))

print('\n=== NON-POP NUMERIC RANGES ===')
print('  %s: min=%.2f  max=%.2f  zeros=%d' % (area_col, df[area_col].min(), df[area_col].max(), (df[area_col]==0).sum()))
print('  %s: min=%d  max=%d  zeros=%d' % (density_col, df[density_col].min(), df[density_col].max(), (df[density_col]==0).sum()))
gr = df['growth rate'].str.replace('%','').astype(float)
wp = df['world percentage'].str.replace('%','').astype(float)
print('  growth_rate: min=%.2f  max=%.2f' % (gr.min(), gr.max()))
print('  world_pct:   min=%.4f  max=%.2f' % (wp.min(), wp.max()))

print('\n=== TEXT ISSUES ===')
print('  Whitespace country:', (df['country'].str.strip()!=df['country']).sum())
print('  Whitespace cca3:',    (df['cca3'].str.strip()!=df['cca3']).sum())
print('  cca3 not 3-char:',   (df['cca3'].str.len()!=3).sum())
print('  continent categories:', df['continent'].unique().tolist())
print('  Lowercase continent?', df['continent'].str.strip().ne(df['continent']).sum())

print('\n=== POPULATION TREND (decreasing from older->newer) ===')
flag = []
for i, row in df[pop_sorted].iterrows():
    vals = [row[c] for c in pop_sorted]
    for j in range(len(vals)-1):
        if vals[j+1] < vals[j]:
            flag.append({'row':i,'country':df.loc[i,'country'],
                         'from_col':pop_sorted[j],'from_val':vals[j],
                         'to_col':pop_sorted[j+1],'to_val':vals[j+1]})
            break
print('  Rows with any population decrease (older->newer):', len(flag))
for r in flag[:15]:
    print('    %s | %s=%s -> %s=%s' % (r['country'],r['from_col'],'{:,}'.format(r['from_val']),r['to_col'],'{:,}'.format(r['to_val'])))

print('\n=== WORLD TOTAL VERIFICATION ===')
print('  Sum 2023 population:', '{:,}'.format(df['2023 population'].sum()))
print('  Sum world_pct:', round(wp.sum(), 3))
print('  World pop from UN 2023 estimate: ~8,045,311,447')

print('\n=== OUTLIERS - growth_rate ===')
q1,q3 = gr.quantile(.25), gr.quantile(.75)
iqr = q3-q1
out = df[(gr<q1-1.5*iqr)|(gr>q3+1.5*iqr)]
print('  Outlier count:', len(out))
print(out[['country','continent']].assign(growth_rate=gr[out.index]).to_string())

print('\n=== MELT TEST (first 3 rows) ===')
df_tmp = df.copy()
df_tmp['growth_rate'] = gr
df_tmp['world_pct'] = wp
df_tmp = df_tmp.drop(columns=['growth rate','world percentage'])
id_vars = ['rank','cca3','country','continent',area_col,density_col,'growth_rate','world_pct']
df_melt = df_tmp.melt(id_vars=id_vars, value_vars=pop_sorted, var_name='year_col', value_name='population')
df_melt['year'] = df_melt['year_col'].str.extract(r'(\d{4})').astype(int)
df_melt = df_melt.drop(columns='year_col').sort_values(['rank','year']).reset_index(drop=True)
print('Melted shape:', df_melt.shape)
print(df_melt.head(12)[['country','year','population']].to_string())
print('  Melted world total 2023:', '{:,}'.format(df_melt[df_melt['year']==2023]['population'].sum()))
