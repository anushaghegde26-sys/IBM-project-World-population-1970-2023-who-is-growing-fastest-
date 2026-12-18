"""
Remove specific sections and nav links from the report.
Sections to remove: profile, cleaning, distribution (both), correlation
Nav links to remove: #profile, #cleaning, #distribution (both), #correlation
Everything else stays unchanged.
"""
import re

with open('output/world_population_report.html', encoding='utf-8') as f:
    html = f.read()

original_len = len(html)

# ── 1. Remove nav links (exact line matches) ──────────────────
nav_links_to_remove = [
    '    <a class="nav-link" href="#profile">🔎 Dataset Profile</a>\n',
    '    <a class="nav-link" href="#cleaning">🧹 Data Cleaning</a>\n',
    '    <a class="nav-link" href="#distribution">📊 Distribution</a>\n',
    '    <a class="nav-link" href="#correlation">🔗 Correlation</a>\n',
]
for link in nav_links_to_remove:
    count = html.count(link)
    html = html.replace(link, '')
    print('Removed nav link (%dx): %s' % (count, link.strip().encode('ascii','replace').decode()))

# ── 2. Remove sections by comment anchor + </section> ─────────
# Pattern: find the comment marker, then consume everything up to and including </section>
sections_to_remove = [
    'Dataset Profile',
    'Data Cleaning',
    'Data Distribution',   # matches both occurrences
    'Data Correlation',
]

for sec_name in sections_to_remove:
    # Match: <!-- ══════ SECTION: {name} ══════ --> ... </section>
    # Use non-greedy to stop at the FIRST </section> after the comment
    pattern = r'    <!-- ══════ SECTION: ' + re.escape(sec_name) + r' ══════ -->.*?</section>'
    matches = re.findall(pattern, html, flags=re.DOTALL)
    print(f'  Found {len(matches)} match(es) for section: {sec_name}')
    html, n = re.subn(pattern, '', html, flags=re.DOTALL)
    # consume the blank line left behind
    html = html.replace('\n\n\n', '\n\n')
    print(f'  Removed {n} instance(s) of section: {sec_name}')

# ── 3. Write back ─────────────────────────────────────────────
with open('output/world_population_report.html', 'w', encoding='utf-8') as f:
    f.write(html)

final_len = len(html)
print('\nDone. File: %d KB -> %d KB (removed %d KB)' % (original_len//1024, final_len//1024, (original_len-final_len)//1024))

# ── 4. Verify remaining sections ─────────────────────────────
remaining = re.findall(r'<!-- ══════ SECTION: (.+?) ══════ -->', html)
print('Remaining sections:', remaining)
remaining_nav = re.findall(r'href="#(\w+)"', html)
print('Remaining nav hrefs:', sorted(set(remaining_nav)))
