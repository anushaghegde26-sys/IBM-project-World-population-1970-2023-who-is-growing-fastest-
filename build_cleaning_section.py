"""
Generates and injects the 'Data Cleaning' section into the report.
"""
import re

# ── Build the section HTML ─────────────────────────────────────
# Colours
GREEN  = {'bg':'#f0fdf4','border':'#22c55e','badge_bg':'#dcfce7','text':'#15803d'}
YELLOW = {'bg':'#fefce8','border':'#eab308','badge_bg':'#fef9c3','text':'#854d0e'}
BLUE   = {'bg':'#eff6ff','border':'#3b82f6','badge_bg':'#dbeafe','text':'#1d4ed8'}
RED    = {'bg':'#fef2f2','border':'#ef4444','badge_bg':'#fee2e2','text':'#b91c1c'}

def badge(label, color):
    c = color
    return (f'<span style="display:inline-block;background:{c["badge_bg"]};color:{c["text"]};'
            f'border:1px solid {c["border"]}44;border-radius:12px;padding:2px 9px;'
            f'font-size:10px;font-weight:700">{label}</span>')

def check_row(icon, check, finding, action, status_color):
    c = status_color
    return f'''<tr>
      <td style="padding:10px 12px;font-size:13px;font-weight:600;color:#1e3a5f;white-space:nowrap">{icon} {check}</td>
      <td style="padding:10px 12px;font-size:12px;color:#374151">{finding}</td>
      <td style="padding:10px 12px;font-size:12px;color:{c["text"]};font-weight:600">{action}</td>
    </tr>'''

rows = (
    check_row('🔍','Missing Values',
              'All 17 columns checked — <strong>0 null values</strong> found across 234 rows.',
              '✅ No action needed',
              GREEN) +

    check_row('🔁','Duplicate Rows',
              '<strong>0 duplicate rows</strong> detected using full-row comparison.',
              '✅ No action needed',
              GREEN) +

    check_row('🔤','Column Name Encoding',
              'Two column names contained an encoding artifact: <code>area (km<span style="color:#ef4444">&#65533;</span>)</code> and <code>density (km<span style="color:#ef4444">&#65533;</span>)</code> — the ² symbol was stored as a replacement character (U+FFFD) due to UTF-8/Latin-1 mismatch on read.',
              '🛠️ Renamed to <code>area_col</code> / <code>density_col</code> using pattern matching at runtime',
              YELLOW) +

    check_row('📝','Data Types — growth rate',
              '<code>growth rate</code> column was stored as <strong>string</strong> with a "%" suffix (e.g. "0.81%", "-7.45%"). Cannot be used in calculations as-is.',
              '🛠️ Stripped "%" → cast to <code>float64</code> → renamed <code>growth_rate</code>',
              YELLOW) +

    check_row('📝','Data Types — world percentage',
              '<code>world percentage</code> column was stored as <strong>string</strong> with a "%" suffix (e.g. "17.85%"). Same issue as growth rate.',
              '🛠️ Stripped "%" → cast to <code>float64</code> → renamed <code>world_pct</code>',
              YELLOW) +

    check_row('🏔️','Zero Density Values',
              '<strong>2 territories</strong> have density = 0: <strong>Greenland</strong> (pop 56,643 / area 2,166,086 km²) and <strong>Falkland Islands</strong> (pop 3,791 / area 12,173 km²). True density rounds to <1 per km², stored as integer 0 — not an error, just a precision artefact.',
              '📌 Retained as-is; noted as valid integer rounding',
              BLUE) +

    check_row('🌍','Duplicate Area Values',
              '<strong>2 coincidental area matches</strong> found: Saint Kitts & Nevis = Niue (261 km²) and Nauru = Saint Barthélemy (21 km²). These are distinct countries with the same real-world area — not data errors.',
              '✅ No action needed — confirmed genuine coincidence',
              GREEN) +

    check_row('📊','Negative Population',
              'All 9 population year columns checked — <strong>0 negative values</strong> and <strong>0 zero values</strong> found.',
              '✅ No action needed',
              GREEN) +

    check_row('🔑','Identifier Consistency',
              'All 234 rows have unique <code>rank</code> (1–234 continuous), unique <code>cca3</code> codes (all exactly 3 chars), and unique <code>country</code> names. No whitespace padding in country names.',
              '✅ No action needed',
              GREEN) +

    check_row('🗺️','Continent Values',
              '6 unique continents found: Africa (57), Asia (50), Europe (50), North America (40), Oceania (23), South America (14). No unexpected categories or misspellings.',
              '✅ No action needed',
              GREEN)
)

# Before / After comparison block
before_after = '''
<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:20px;margin-bottom:20px">
  <div style="background:#fef2f2;border:1px solid #fca5a5;border-radius:10px;padding:16px 20px">
    <div style="font-size:12px;font-weight:700;color:#b91c1c;text-transform:uppercase;letter-spacing:.6px;margin-bottom:12px">⚠️ Before Cleaning</div>
    <ul style="list-style:none;padding:0;font-size:12px;color:#374151;line-height:2.2">
      <li>🔴 <code>growth rate</code> → dtype <strong>str</strong>, values like "0.81%"</li>
      <li>🔴 <code>world percentage</code> → dtype <strong>str</strong>, values like "17.85%"</li>
      <li>🟡 Column names <code>area (km&#65533;)</code>, <code>density (km&#65533;)</code> had encoding artifact</li>
      <li>🟡 2 territories with density = 0 (integer rounding)</li>
      <li>✅ 0 nulls, 0 duplicates, 0 negative populations</li>
    </ul>
  </div>
  <div style="background:#f0fdf4;border:1px solid #86efac;border-radius:10px;padding:16px 20px">
    <div style="font-size:12px;font-weight:700;color:#15803d;text-transform:uppercase;letter-spacing:.6px;margin-bottom:12px">✅ After Cleaning</div>
    <ul style="list-style:none;padding:0;font-size:12px;color:#374151;line-height:2.2">
      <li>✅ <code>growth_rate</code> → dtype <strong>float64</strong>, values like 0.81</li>
      <li>✅ <code>world_pct</code> → dtype <strong>float64</strong>, values like 17.85</li>
      <li>✅ Columns referenced via pattern matching — encoding-safe</li>
      <li>📌 Density = 0 retained with documentation note</li>
      <li>✅ Dataset fully analysis-ready: 234 rows × 17 columns</li>
    </ul>
  </div>
</div>'''

# Summary verdict
verdict = '''
<div style="background:linear-gradient(135deg,#003087 0%,#1d4ed8 100%);border-radius:10px;padding:16px 20px;display:flex;align-items:flex-start;gap:14px">
  <div style="font-size:28px;flex-shrink:0">🏆</div>
  <div>
    <div style="font-size:13px;font-weight:700;color:#FFD700;margin-bottom:4px">Overall Data Quality: Excellent</div>
    <div style="font-size:12px;color:#c8d8f0;line-height:1.75">
      The dataset was in <strong style="color:#fff">near-perfect condition</strong> on arrival. Only 2 type-casting fixes were required
      (<code style="color:#FFD700">growth rate</code> and <code style="color:#FFD700">world percentage</code> strings → floats)
      and 1 column-name encoding issue was handled gracefully at runtime.
      No rows were dropped. No values were imputed. The data is <strong style="color:#fff">complete, consistent, and analysis-ready</strong>.
    </div>
  </div>
</div>'''

section_html = f'''    <!-- ══════ SECTION: Data Cleaning ══════ -->
    <section id="cleaning">
      <h2>🧹 Data Cleaning</h2>

      <!-- intro -->
      <div style="background:#fff;border-radius:10px;padding:16px 20px;margin-bottom:20px;box-shadow:0 2px 8px rgba(0,0,0,.1);font-size:13px;color:#374151;line-height:1.75">
        A systematic audit was run on the raw CSV before analysis. Each column was checked for
        <strong>nulls, duplicates, type mismatches, encoding issues, outliers, and logical consistency</strong>.
        The table below documents every check performed and the action taken.
      </div>

      <!-- checklist table -->
      <div style="background:#fff;border-radius:10px;overflow:hidden;margin-bottom:4px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
        <div style="padding:12px 16px;border-bottom:1px solid #e5e7eb;font-size:13px;font-weight:700;color:#1e3a5f">
          Quality Checks — 10 checks performed
        </div>
        <table style="width:100%;border-collapse:collapse">
          <thead>
            <tr style="background:#f7f8fa">
              <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;text-align:left;border-bottom:1px solid #e5e7eb;white-space:nowrap">Check</th>
              <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;text-align:left;border-bottom:1px solid #e5e7eb">Finding</th>
              <th style="padding:9px 12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#57606a;text-align:left;border-bottom:1px solid #e5e7eb;white-space:nowrap">Action Taken</th>
            </tr>
          </thead>
          <tbody>{rows}</tbody>
        </table>
      </div>

      {before_after}
      {verdict}
    </section>'''

# ── Inject into the HTML ───────────────────────────────────────
with open('output/world_population_report.html', encoding='utf-8') as f:
    html = f.read()

# 1. Add nav link after "About Data"
html = html.replace(
    '<a class="nav-link" href="#overview">📋 Dataset Overview</a>',
    '<a class="nav-link" href="#cleaning">🧹 Data Cleaning</a>\n    <a class="nav-link" href="#overview">📋 Dataset Overview</a>'
)

# 2. Insert section before Overview section
target = '    <!-- ── Section 1: Overview KPIs ── -->'
html = html.replace(target, section_html + '\n\n' + target)

with open('output/world_population_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('Data Cleaning section injected.')
print(f'File size: {len(html)//1024} KB')
