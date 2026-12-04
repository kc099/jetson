"""Compare two project builds outside LAN2: netlist pin->net, values, footprints, and symbol placements per sheet."""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexpr import parse, find, find1, unq  # noqa: E402
from cmp_lan2 import load  # noqa: E402  (prints LAN2 compare on import - harmless)

a_dir, b_dir, a_net, b_net = sys.argv[1:5]
lan2 = lambda r: re.match(r'^(U|R|C|Y|J|L|FB|#FLG)8\d\d$', r)
a_c, a_p = load(a_net)
b_c, b_p = load(b_net)
nd = [k for k in set(a_p) | set(b_p) if not lan2(k[0]) and a_p.get(k) != b_p.get(k)]
cd = [r for r in set(a_c) | set(b_c) if not lan2(r) and a_c.get(r) != b_c.get(r)]
print('non-LAN2 net diffs:', len(nd), sorted(nd)[:10])
print('non-LAN2 part diffs:', len(cd), sorted(cd)[:10])


def placements(d):
    out = {}
    for f in glob.glob(os.path.join(d, '*.kicad_sch')):
        if 'LAN2' in os.path.basename(f):
            continue
        root = parse(open(f, encoding='utf-8').read())
        for s in find(root, 'symbol'):
            props = {unq(p[1]): unq(p[2]) for p in find(s, 'property')}
            at = find1(s, 'at')
            unit = find1(s, 'unit')
            out[(os.path.basename(f), props.get('Reference'), unq(unit[1]) if unit else '1')] = tuple(at[1:]) if at else None
        out[(os.path.basename(f), '#wires', '')] = len(find(root, 'wire'))
        out[(os.path.basename(f), '#labels', '')] = len(find(root, 'label')) + len(find(root, 'global_label'))
        out[(os.path.basename(f), '#text', '')] = len(find(root, 'text'))
    return out


pa, pb = placements(a_dir), placements(b_dir)
diff = [k for k in set(pa) | set(pb) if pa.get(k) != pb.get(k)]
print('placement/wire/label diffs outside LAN2:', len(diff))
for k in sorted(diff, key=str)[:15]:
    print('  ', k, pa.get(k), '->', pb.get(k))
