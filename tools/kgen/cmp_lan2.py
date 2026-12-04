"""Compare LAN2 sheet (refs 8xx) between two KiCad s-expression netlists: values, footprints, pin->net."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexpr import parse, find, find1, unq  # noqa: E402


def load(path):
    root = parse(open(path, encoding='utf-8').read())
    comps, pins = {}, {}
    for c in find(find1(root, 'components'), 'comp'):
        ref = unq(find1(c, 'ref')[1])
        fp = find1(c, 'footprint')
        comps[ref] = (unq(find1(c, 'value')[1]), unq(fp[1]) if fp else '')
    for n in find(find1(root, 'nets'), 'net'):
        name = unq(find1(n, 'name')[1])
        for nd in find(n, 'node'):
            pins[(unq(find1(nd, 'ref')[1]), unq(find1(nd, 'pin')[1]))] = name
    return comps, pins


if __name__ == "__main__":
  a_c, a_p = load(sys.argv[1])
  b_c, b_p = load(sys.argv[2])
  sel = lambda r: re.match(r'^(U|R|C|Y|J|L|FB|#FLG)8\d\d$', r)
  ra = {r for r in a_c if sel(r)}
  rb = {r for r in b_c if sel(r)}
  print('LAN2 refs A/B:', len(ra), len(rb))
  print('refs only in A:', sorted(ra - rb))
  print('refs only in B:', sorted(rb - ra))
  for r in sorted(ra & rb):
      if a_c[r] != b_c[r]:
          print('diff part', r, a_c[r], '->', b_c[r])
  npins = 0
  for k in sorted(set(a_p) | set(b_p)):
      if not sel(k[0]):
          continue
      npins += 1
      if a_p.get(k) != b_p.get(k):
          print('diff net', k, a_p.get(k), '->', b_p.get(k))
  print('LAN2 pins compared:', npins, '| total comps A/B:', len(a_c), len(b_c), '| total pins A/B:', len(a_p), len(b_p))
