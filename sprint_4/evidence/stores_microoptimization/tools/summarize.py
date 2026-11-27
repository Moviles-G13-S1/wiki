import json, sys, collections
prefix = sys.argv[1]
ev = json.load(open(prefix + '.trace.json'))['traceEvents']
iso = json.load(open(prefix + '.isolates.json'))
ts = [e['ts'] for e in ev if 'ts' in e]
out = {'recordedSeconds': round((max(ts) - min(ts)) / 1e6, 1), 'events': len(ev)}
# Stores grouping async tasks
b = {e['id']: e for e in ev if e.get('name') == 'Stores grouping' and e['ph'] == 'b'}
g = []
for e in ev:
    if e.get('name') == 'Stores grouping' and e['ph'] == 'e' and e['id'] in b:
        s = b[e['id']]
        g.append({'fromCache': s['args'].get('fromCache'), 'products': s['args'].get('products'), 'ms': round((e['ts'] - s['ts']) / 1000, 2)})
out['storesGroupings'] = g
out['storesReused'] = sum(1 for e in ev if e.get('name') == 'Stores snapshot reused')
out['groupingIsolatesStarted'] = sum(1 for n in iso if n == 'groupProductsByStore')
# Widget builds (B events per widget name on the UI thread)
widgets = ['StoresScreen', '_StoreTile', 'StoreLogo', '_Overview', 'CachedNetworkImage', '_StoreProductTile', 'StoreDetailScreen']
c = collections.Counter(e['name'] for e in ev if e.get('ph') == 'B' and e.get('name') in widgets)
out['widgetBuilds'] = {w: c.get(w, 0) for w in widgets}
out['totalGroupingMs'] = round(sum(x['ms'] for x in g), 2)
print(json.dumps(out, indent=2))
json.dump(out, open(prefix + '.summary.json', 'w'), indent=2)
