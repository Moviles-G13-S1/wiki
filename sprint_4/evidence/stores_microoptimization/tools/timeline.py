import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def load(p):
    ev = json.load(open(p + '.trace.json'))['traceEvents']
    t0 = min(e['ts'] for e in ev if 'ts' in e)
    sec = lambda e: (e['ts'] - t0) / 1e6
    screen = [sec(e) for e in ev if e.get('name') == 'StoresScreen' and e.get('ph') == 'B']
    start = (screen[0] if screen else 0) - 0.5
    rows = {}
    b = {e['id']: e for e in ev if e.get('name') == 'Stores grouping' and e['ph'] == 'b'}
    rows['Stores grouping\n(isolate)'] = [(sec(b[e['id']]) - start, (e['ts'] - b[e['id']]['ts']) / 1e6)
        for e in ev if e.get('name') == 'Stores grouping' and e['ph'] == 'e' and e['id'] in b]
    rows['Stores snapshot\nreused'] = [(sec(e) - start, 0) for e in ev if e.get('name') == 'Stores snapshot reused']
    rows['_StoreTile build'] = [(sec(e) - start, 0) for e in ev if e.get('name') == '_StoreTile' and e.get('ph') == 'B']
    rows['Pull to refresh'] = [(sec(e) - start, 0) for e in ev if e.get('name') == 'RefreshProgressIndicator' and e.get('ph') == 'B' and sec(e) > start + 1][:1]
    rows['Store page'] = [(sec(e) - start, 0) for e in ev if e.get('name') == 'StoreDetailScreen' and e.get('ph') == 'B']
    return rows

fig, axes = plt.subplots(2, 1, figsize=(11, 6.2), sharex=False)
colors = {'Stores grouping\n(isolate)': '#c0392b', 'Stores snapshot\nreused': '#27ae60', '_StoreTile build': '#2c3e50', 'Pull to refresh': '#7f8c8d', 'Store page': '#7f8c8d'}
for ax, (p, title) in zip(axes, [('before', 'Before: every snapshot is regrouped'), ('after', 'After: identical snapshots reuse the grouping')]):
    rows = load(p)
    names = list(rows)
    for i, n in enumerate(names):
        y = len(names) - 1 - i
        for x, w in rows[n]:
            ax.vlines(x, y - 0.32, y + 0.32, color=colors[n], linewidth=2 if 'grouping' in n else 1.2)
        ax.text(-0.15, y, f'{len(rows[n])}' if n not in ('Pull to refresh', 'Store page') else '', ha='right', va='center', fontsize=9, color=colors[n], fontweight='bold')
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(list(reversed(names)), fontsize=9)
    ax.set_xlim(-0.6, max(x for r in rows.values() for x, _ in r) + 1)
    ax.set_title(title, loc='left', fontsize=11)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='x', alpha=.25)
axes[1].set_xlabel('Seconds since Your stores opened (profile build, iPhone, VM timeline)')
fig.suptitle('Stores view timeline: open, pull to refresh, open a store', fontsize=12, x=0.01, ha='left')
fig.tight_layout()
fig.savefig('stores_timeline_before_after.png', dpi=150)
print('ok')
