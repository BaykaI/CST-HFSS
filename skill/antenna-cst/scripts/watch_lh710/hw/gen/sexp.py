"""Minimal KiCad S-expression helpers: parse libraries, dump schematics."""
import copy
import os
import re

LIB = 'C:/Program Files/KiCad/10.0/share/kicad/symbols'


def parse(text):
    tok = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+')
    stack = [[]]
    for m in tok.finditer(text):
        t = m.group(0)
        if t == '(':
            stack.append([])
        elif t == ')':
            x = stack.pop()
            stack[-1].append(x)
        else:
            stack[-1].append(t)
    return stack[0][0]


def unq(s):
    if isinstance(s, str) and s.startswith('"'):
        return s[1:-1].replace('\\"', '"')
    return s


def q(s):
    return '"' + str(s).replace('"', '\\"') + '"'


def find(node, head):
    return [c for c in node if isinstance(c, list) and c and c[0] == head]


def dump(n, ind=0):
    if not isinstance(n, list):
        return n
    if all(not isinstance(c, list) for c in n):
        return '(' + ' '.join(n) + ')'
    s = '(' + ' '.join(c for c in n if not isinstance(c, list))
    for c in n:
        if isinstance(c, list):
            s += '\n' + '\t' * (ind + 1) + dump(c, ind + 1)
    return s + ')'


_cache = {}


def lib(name):
    if name not in _cache:
        path = LIB + '/' + name + '.kicad_sym'
        own = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', name + '.kicad_sym')
        if os.path.exists(own):          # своя библиотека проекта важнее штатной
            path = own
        _cache[name] = parse(open(path, encoding='utf-8').read())
    return _cache[name]


def symbol(libname, sym):
    for s in find(lib(libname), 'symbol'):
        if unq(s[1]) == sym:
            return s
    raise KeyError(sym)


def flat_symbol(libname, sym):
    """Symbol definition with `extends` resolved, named Lib:Sym (schematic lib_symbols form)."""
    s = copy.deepcopy(symbol(libname, sym))
    ext = find(s, 'extends')
    if ext:
        pname = unq(ext[0][1])
        parent = flat_symbol(libname, pname)
        parent[1] = q(pname)
        child_props = {unq(p[1]): p for p in find(s, 'property')}
        out = [parent[0], q(sym)]
        for c in parent[2:]:
            if isinstance(c, list) and c[0] == 'property' and unq(c[1]) in child_props:
                out.append(child_props.pop(unq(c[1])))
            elif isinstance(c, list) and c[0] == 'symbol':
                c[1] = q(unq(c[1]).replace(pname, sym, 1))
                out.append(c)
            else:
                out.append(c)
        for p in child_props.values():
            out.insert(2, p)
        s = out
    s[1] = q(libname + ':' + sym)
    return s


def pins(libname, sym):
    s = flat_symbol(libname, sym)
    out = []
    for sub in find(s, 'symbol'):
        for p in find(sub, 'pin'):
            at = find(p, 'at')[0]
            nm = unq(find(p, 'name')[0][1])
            num = unq(find(p, 'number')[0][1])
            out.append(dict(num=num, name=nm, type=p[1], x=float(at[1]), y=float(at[2]),
                            a=int(float(at[3])) if len(at) > 3 else 0))
    return out
