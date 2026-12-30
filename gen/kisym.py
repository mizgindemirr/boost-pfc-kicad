"""Minimal reader for KiCad .kicad_sym libraries: extract a symbol block (with 'extends' flattened) and its pins."""
import os, re

SYMDIR = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "KiCad", "10.0", "share", "kicad", "symbols")


def tokenize(s):
    return re.findall(r'"(?:[^"\\]|\\.)*"|\(|\)|[^\s()"]+', s)


def parse(tokens, i=0):
    out = []
    while i < len(tokens):
        t = tokens[i]
        if t == "(":
            sub, i = parse(tokens, i + 1)
            out.append(sub)
        elif t == ")":
            return out, i + 1
        else:
            out.append(t)
            i += 1
    return out, i


def dump(x):
    if isinstance(x, list):
        return "(" + " ".join(dump(e) for e in x) + ")"
    return x


_cache = {}


def lib(name):
    if name not in _cache:
        txt = open(os.path.join(SYMDIR, name + ".kicad_sym"), encoding="utf-8").read() if not os.path.isabs(name) \
            else open(name, encoding="utf-8").read()
        tree, _ = parse(tokenize(txt))
        _cache[name] = {s[1].strip('"'): s for s in tree[0][1:] if isinstance(s, list) and s and s[0] == "symbol"}
    return _cache[name]


def get(libname, sym):
    """flattened symbol tree (list), named '<lib>:<sym>' for lib_symbols"""
    L = lib(libname)
    s = [e for e in L[sym]]
    ext = [e for e in s if isinstance(e, list) and e[0] == "extends"]
    if ext:
        base = get(libname, ext[0][1].strip('"'))
        bname = ext[0][1].strip('"')
        s = [e for e in s if not (isinstance(e, list) and e[0] == "extends")]
        props = {e[1]: e for e in s if isinstance(e, list) and e[0] == "property"}
        new = [base[0], base[1]]
        for e in base[2:]:
            if isinstance(e, list) and e[0] == "property" and e[1] in props:
                new.append(props.pop(e[1]))
            elif isinstance(e, list) and e[0] == "symbol":
                sub = list(e); sub[1] = sub[1].replace(f'"{bname}_', f'"{sym}_')
                new.append(sub)
            else:
                new.append(e)
        new[1] = f'"{sym}"'
        new += list(props.values())
        s = new
    return s


def pins(symtree):
    """{pin_number: (x, y, angle, name, etype)} in symbol coordinates (y up), unit 1/common only"""
    out = {}
    for e in symtree:
        if isinstance(e, list) and e and e[0] == "symbol":
            unit = e[1].strip('"').rsplit("_", 2)
            for p in e[2:]:
                if isinstance(p, list) and p and p[0] == "pin":
                    at = next(q for q in p if isinstance(q, list) and q[0] == "at")
                    num = next(q for q in p if isinstance(q, list) and q[0] == "number")[1].strip('"')
                    nm = next(q for q in p if isinstance(q, list) and q[0] == "name")[1].strip('"')
                    ln = next((q for q in p if isinstance(q, list) and q[0] == "length"), ["", "0"])[1]
                    out[num] = (float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0, nm, p[1],
                                int(unit[1]), float(ln))
    return out


def prop(symtree, key):
    for e in symtree:
        if isinstance(e, list) and e and e[0] == "property" and e[1].strip('"') == key:
            return e[2].strip('"')
    return None
