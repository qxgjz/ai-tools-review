# -*- coding: utf-8 -*-
import io, os
p = 'gsc-ga4-report/2026-12-12_gsc.md'
s = io.open(p, encoding='utf-8-sig').read()
# add missing table headers
s = s.replace('## Top Pages (report caps at top 20 rows)\n\n| / |',
              '## Top Pages (report caps at top 20 rows)\n\n| Page | Clicks | Impressions | CTR | Position |\n|---|---|---|---|---|\n| / |')
s = s.replace('## Top Queries\n\n| agent runtime |',
              '## Top Queries\n\n| Query | Clicks | Impressions | CTR | Position |\n|---|---|---|---|---|\n| agent runtime |')
io.open(p, 'w', encoding='utf-8-sig', newline='\n').write(s)

src = 'gsc-ga4-report/ga4_2026-12-12.md'
if os.path.exists(src):
    dst = 'gsc-ga4-report/ga4_20261212.md'
    io.open(dst, 'w', encoding='utf-8-sig', newline='\n').write(io.open(src, encoding='utf-8-sig').read())
    os.remove(src)
    print('ga4 renamed ->', dst)
else:
    print('ga4 source missing')
print('gsc header fixed')
