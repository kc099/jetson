"""Minimal KiCad S-expression parser / writer that preserves quoted-vs-bare atoms."""


class Q(str):
    """A quoted string atom. Content is stored *escaped* exactly as in the file."""


def q(text):
    """Make a quoted atom from plain text (escapes backslash, quote, newline)."""
    return Q(str(text).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n'))


def unq(atom):
    """Plain text of a quoted atom."""
    s = str(atom)
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            nxt = s[i + 1]
            out.append('\n' if nxt == 'n' else nxt)
            i += 2
        else:
            out.append(s[i])
            i += 1
    return ''.join(out)


def parse(text):
    stack = [[]]
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == '(':
            stack.append([])
            i += 1
        elif c == ')':
            x = stack.pop()
            stack[-1].append(x)
            i += 1
        elif c in ' \t\r\n':
            i += 1
        elif c == '"':
            j = i + 1
            while text[j] != '"':
                j += 2 if text[j] == '\\' else 1
            stack[-1].append(Q(text[i + 1:j]))
            i = j + 1
        else:
            j = i
            while j < n and text[j] not in ' \t\r\n()':
                j += 1
            stack[-1].append(text[i:j])
            i = j
    return stack[0][0]


def _atom(a):
    if isinstance(a, Q):
        return '"' + str(a) + '"'
    if isinstance(a, float):
        s = ('%.4f' % a).rstrip('0').rstrip('.')
        return '0' if s in ('-0', '') else s
    return str(a)


def dumps(node, indent=0):
    if not isinstance(node, list):
        return _atom(node)
    atoms = [x for x in node if not isinstance(x, list)]
    subs = [x for x in node if isinstance(x, list)]
    pad = '\t' * indent
    if not subs:
        return pad + '(' + ' '.join(_atom(a) for a in node) + ')'
    # keep leading atoms on the first line, nested lists below (preserving order)
    lines = []
    head = []
    k = 0
    while k < len(node) and not isinstance(node[k], list):
        head.append(_atom(node[k]))
        k += 1
    lines.append(pad + '(' + ' '.join(head))
    for x in node[k:]:
        if isinstance(x, list):
            lines.append(dumps(x, indent + 1))
        else:
            lines.append(pad + '\t' + _atom(x))
    lines.append(pad + ')')
    return '\n'.join(lines)


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def find1(node, key, default=None):
    r = find(node, key)
    return r[0] if r else default
