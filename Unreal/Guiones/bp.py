# Traductor: convierte un Python reducido en nodos de Blueprint (sin compilador de C++).
import ast, unreal
B = unreal.BlueprintEditorLibrary; P = None
for n in dir(unreal):
    if n.startswith('BlueprintGraphPin') and hasattr(getattr(unreal, n), 'try_create_connection'): P = getattr(unreal, n)
KM, KS, AR = 'KismetMathLibrary.', 'KismetStringLibrary.', 'KismetArrayLibrary.'
TIPO = dict(int='Integer', float='Float (double-precision)', bool='Boolean', str='String', vec='Vector Structure', vec2='Vector2D Structure', color='LinearColor Structure', hit='HitResult Structure')
class Err(Exception): pass
class Lit:
    def __init__(s, v, t): s.v, s.t = v, t
class Comp:
    def __init__(s, bp, vars):
        s.bp, s.vars, s.g, s.n, s.funs, s.tipos = bp, vars, B.find_event_graph(bp), 0, {}, {}
        for k, t in vars.items():
            a = t.startswith('['); x = t.strip('[]'); x = TIPO.get(x, x); ok, pt = s.ptype(('Array of ' if a else '') + x)
            if not ok: raise Err('tipo ' + t)
            if not B.add_member_variable(bp, k, pt): raise Err('variable ' + k)
        B.compile_blueprint(bp)
    def ptype(s, txt):
        r = B.pin_type_from_text(txt)
        return r if isinstance(r, tuple) else (r is not None, r)
    def nodo(s, ref):
        s.n += 1; n = B.create_node_from_reference(s.g, ref, unreal.Vector2D(300 * (s.n % 60), 220 * (s.n // 60)))
        if not n: raise Err('nodo ' + ref + s.donde())
        return n
    def donde(s): return ' (línea %s)' % getattr(s, 'lin', '?')
    def pin(s, n, name, ent):
        for p in B.list_all_pins(n):
            if str(P.get_pin_name(p)).lower().replace(' ', '') == name.lower().replace(' ', '') and ('INPUT' in str(P.get_pin_direction(p))) == ent: return p
        raise Err('pin %s en %s: %s%s' % (name, B.get_node_reference(n), [str(P.get_pin_name(p)) for p in B.list_all_pins(n)], s.donde()))
    def une(s, a, b):
        if not P.try_create_connection(a, b): raise Err('no une %s -> %s%s' % (P.get_pin_name(a), P.get_pin_name(b), s.donde()))
    def pon(s, n, name, v):
        p = s.pin(n, name, True)
        if isinstance(v, Lit):
            if not P.set_pin_value(p, v.v): raise Err('valor %s=%s en %s%s' % (name, v.v, B.get_node_reference(n), s.donde()))
        else: s.une(v[0], p)
    def cadena(s, n):
        e = s.pin(n, 'execute', True)
        for a in s.ab: s.une(a, e)
        s.ab = [s.pin(n, 'then', False)]
    # ---- expresiones
    def lee(s, k):
        t = s.vars[k]; return (s.pin(s.nodo('self.' + k), k, False), t)
    def llama(s, ref, kw, sal='ReturnValue', t=None):
        n = s.nodo(ref)
        for k, v in sorted(kw.items(), key=lambda z: isinstance(z[1], Lit)): s.pon(n, k, v)
        if any(str(P.get_pin_name(p)).lower() == 'execute' for p in B.list_all_pins(n)): s.cadena(n)
        s.ult = n
        if t is None: return None
        return (s.pin(n, sal, False), t)
    def flo(s, v):
        if v.__class__ is Lit: return Lit(v.v, 'float') if v.t == 'int' else v
        return s.llama(KM + 'Conv_IntToDouble', {'InInt': v}, t='float') if v[1] == 'int' else v
    def tp(s, v): return v.t if isinstance(v, Lit) else v[1]
    def e(s, x):
        s.lin = getattr(x, 'lineno', '?')
        if isinstance(x, ast.Constant):
            v = x.value
            if isinstance(v, bool): return Lit('true' if v else 'false', 'bool')
            if isinstance(v, int): return Lit(str(v), 'int')
            if isinstance(v, float): return Lit(repr(v), 'float')
            return Lit(v, 'str')
        if isinstance(x, ast.Name): return s.lee(x.id)
        if isinstance(x, ast.UnaryOp):
            if isinstance(x.op, ast.Not): return s.llama(KM + 'Not_PreBool', {'A': s.e(x.operand)}, t='bool')
            v = s.e(x.operand)
            if isinstance(v, Lit): return Lit('-' + v.v, v.t)
            return s.op('Multiply', v, Lit('-1', 'int'))
        if isinstance(x, ast.BoolOp):
            r = s.e(x.values[0])
            for y in x.values[1:]: r = s.llama(KM + ('BooleanAND' if isinstance(x.op, ast.And) else 'BooleanOR'), {'A': r, 'B': s.e(y)}, t='bool')
            return r
        if isinstance(x, ast.IfExp):
            a, b, c = s.e(x.body), s.e(x.orelse), s.e(x.test); t = s.tp(a)
            if 'float' in (t, s.tp(b)): a, b, t = s.flo(a), s.flo(b), 'float'
            return s.llama(KM + {'float': 'SelectFloat', 'int': 'SelectInt', 'str': 'SelectString', 'vec': 'SelectVector', 'color': 'SelectColor'}[t], {'A': a, 'B': b, 'bPickA': c}, t=t)
        if isinstance(x, ast.Compare):
            a, b = s.e(x.left), s.e(x.comparators[0]); o = {ast.Lt: 'Less', ast.Gt: 'Greater', ast.LtE: 'LessEqual', ast.GtE: 'GreaterEqual', ast.Eq: 'EqualEqual', ast.NotEq: 'NotEqual'}[type(x.ops[0])]; ta, tb = s.tp(a), s.tp(b)
            if ta == 'str': return s.llama(KS + o + '_StrStr', {'A': a, 'B': b}, t='bool')
            if ta == 'int' and tb == 'int': return s.llama(KM + o + '_IntInt', {'A': a, 'B': b}, t='bool')
            return s.llama(KM + o + '_DoubleDouble', {'A': s.flo(a), 'B': s.flo(b)}, t='bool')
        if isinstance(x, ast.BinOp): return s.op({ast.Add: 'Add', ast.Sub: 'Subtract', ast.Mult: 'Multiply', ast.Div: 'Divide', ast.Mod: 'Percent', ast.FloorDiv: 'FloorDiv'}[type(x.op)], s.e(x.left), s.e(x.right))
        if isinstance(x, ast.Subscript):
            t = s.vars[x.value.id].strip('[]'); return s.llama('|GetArrayItem', {'Array': s.lee(x.value.id), 'Dimension 1': s.e(x.slice)}, 'Output', t)
        if isinstance(x, ast.Attribute):
            v = s.e(x.value); t = s.tp(v); c = x.attr.upper()
            f, a = {'vec': ('BreakVector', 'InVec'), 'vec2': ('BreakVector2D', 'InVec')}[t]; return s.llama(KM + f, {a: v}, c, 'float')
        if isinstance(x, ast.Call): return s.call(x)
        raise Err('expresión ' + ast.dump(x) + s.donde())
    def op(s, o, a, b):
        ta, tb = s.tp(a), s.tp(b)
        if isinstance(a, Lit) and isinstance(b, Lit) and ta != 'str': r = eval(a.v + {'Add': '+', 'Subtract': '-', 'Multiply': '*', 'Divide': '/'}[o] + '(' + b.v + ')'); return Lit(repr(r), type(r).__name__)
        if ta == 'str': return s.llama(KS + 'Concat_StrStr', {'A': a, 'B': s.txt(b)}, t='str')
        if ta == 'vec':
            if tb == 'vec': return s.llama(KM + o + '_VectorVector', {'A': a, 'B': b}, t='vec')
            b = s.flo(b); b = s.llama('KismetSystemLibrary.MakeLiteralDouble', {'Value': b}, t='float') if isinstance(b, Lit) else b
            return s.llama(KM + o + '_VectorFloat', {'A': a, 'B': b}, t='vec')
        if o == 'FloorDiv': return s.llama(KM + 'Divide_IntInt', {'A': a, 'B': b}, t='int')
        if ta == 'int' and tb == 'int' and o != 'Divide': return s.llama(KM + o + '_IntInt', {'A': a, 'B': b}, t='int')
        return s.llama(KM + o + '_DoubleDouble', {'A': s.flo(a), 'B': s.flo(b)}, t='float')
    def txt(s, v):
        t = s.tp(v)
        if t == 'str': return v
        if isinstance(v, Lit): return Lit(v.v, 'str')
        return s.llama(KS + {'int': 'Conv_IntToString', 'float': 'Conv_DoubleToString'}[t], {{'int': 'InInt', 'float': 'InDouble'}[t]: v}, t='str')
    def call(s, x, est=False):
        f = x.func.id; a = x.args
        M1 = dict(sin='Sin', cos='Cos', tan='Tan', sqrt='Sqrt', fabs='Abs', exp='Exp')
        if f in M1: return s.llama(KM + M1[f], {'A': s.flo(s.e(a[0]))}, t='float')
        if f in ('min', 'max'):
            p, q = s.e(a[0]), s.e(a[1]); t = 'int' if s.tp(p) == s.tp(q) == 'int' else 'float'
            if t == 'float': p, q = s.flo(p), s.flo(q); return s.llama(KM + 'F' + f.capitalize(), {'A': p, 'B': q}, t=t)
            return s.llama(KM + f.capitalize(), {'A': p, 'B': q}, t=t)
        if f == 'len': return s.llama(AR + 'Array_Length', {'TargetArray': s.lee(a[0].id)}, t='int')
        if f == 'int': return s.llama(KM + 'FTrunc', {'A': s.e(a[0])}, t='int')
        if f == 'redondea': return s.llama(KM + 'Round', {'A': s.e(a[0])}, t='int')
        if f == 'str': return s.txt(s.e(a[0]))
        if f == 'dec': return s.llama('KismetTextLibrary.Conv_TextToString', {'InText': s.llama('KismetTextLibrary.Conv_DoubleToText', {'Value': s.flo(s.e(a[0])), 'MinimumFractionalDigits': Lit('1', 'int'), 'MaximumFractionalDigits': Lit('1', 'int')}, t='text')}, t='str')
        if f == 'vec': return s.llama(KM + 'MakeVector', dict(zip('XYZ', (s.flo(s.e(q)) for q in a))), t='vec')
        if f == 'vec2': return s.llama(KM + 'MakeVector2D', dict(zip('XY', (s.flo(s.e(q)) for q in a))), t='vec2')
        if f == 'color': return s.llama(KM + 'MakeColor', dict(zip('RGBA', (s.flo(s.e(q)) for q in a))), t='color')
        if f == 'norma': return s.llama(KM + 'VSize', {'A': s.e(a[0])}, t='float')
        if f == 'contiene': return s.llama(KS + 'Contains', {'SearchIn': s.e(a[0]), 'Substring': s.e(a[1])}, t='bool')
        if f == 'ue':   # ue('Clase.Funcion', 'tipo de retorno' o '', Pin=valor, ...)
            kw = {('self' if k.arg == 'self_' else k.arg): s.e(k.value) for k in x.keywords}; t = a[1].value if len(a) > 1 else ''
            return s.llama(a[0].value, kw, a[2].value if len(a) > 2 else 'ReturnValue', t or None)
        if f == 'crudo': return Lit(a[0].value, 'crudo')
        if f in s.funs:
            if not est: raise Err('función propia dentro de una expresión: ' + f + s.donde())
            pares = [(k, s.e(q)) for k, q in zip(s.funs[f], a)]
            if len(pares) != len(s.funs[f]): raise Err('argumentos de ' + f + s.donde())
            for k, v in pares: s.guarda(k, v)
            return s.llama('self.' + f, {})
        raise Err('no sé llamar ' + f + s.donde())
    # ---- órdenes
    def guarda(s, k, v):
        if s.vars[k] == 'float': v = s.flo(v)
        n = s.nodo('set self.' + k); s.pon(n, k, v); s.cadena(n)
    def bloque(s, l):
        for x in l:
            s.lin = x.lineno
            if not s.ab: raise Err('código inalcanzable' + s.donde())
            if isinstance(x, (ast.Assign, ast.AugAssign)):
                if isinstance(x, ast.AugAssign): d = x.target; v = s.e(ast.copy_location(ast.BinOp(d, x.op, x.value), x))
                else: d = x.targets[0]; v = s.e(x.value)
                if isinstance(d, ast.Subscript): s.llama(AR + 'Array_Set', {'TargetArray': s.lee(d.value.id), 'Index': s.e(d.slice), 'Item': v})
                else: s.guarda(d.id, v)
            elif isinstance(x, ast.If):
                n = s.rama(); s.pon(n, 'Condition', s.e(x.test)); e = s.pin(n, 'execute', True)
                for a in s.ab: s.une(a, e)
                s.ab = [s.pin(n, 'then', False)]; s.bloque(x.body); si = s.ab; s.ab = [s.pin(n, 'else', False)]; s.bloque(x.orelse); s.ab = si + s.ab
            elif isinstance(x, (ast.While, ast.For)):
                if isinstance(x, ast.For):
                    r = [s.e(q) for q in x.iter.args]; s.guarda(x.target.id, r[0] if len(r) > 1 else Lit('0', 'int')); fin = x.iter.args[-1]
                    test = ast.copy_location(ast.Compare(x.target, [ast.Lt()], [fin]), x)
                else: test = x.test
                n = s.rama(); e = s.pin(n, 'execute', True); s.pon(n, 'Condition', s.e(test))
                for a in s.ab: s.une(a, e)
                s.ab = [s.pin(n, 'then', False)]; s.sal = getattr(s, 'sal', []); s.sal.append([]); s.bloque(x.body)
                if isinstance(x, ast.For): s.guarda(x.target.id, s.op('Add', s.lee(x.target.id), Lit('1', 'int')))
                for a in s.ab: s.une(a, e)
                s.ab = [s.pin(n, 'else', False)] + s.sal.pop()
            elif isinstance(x, ast.Break): s.sal[-1] += s.ab; s.ab = []
            elif isinstance(x, ast.Return): s.ab = []
            elif isinstance(x, ast.Pass): pass
            elif isinstance(x, ast.With):   # with ue(...) as (Pin, variable, Pin, variable): guarda varias salidas
                it = x.items[0]; s.call(it.context_expr, True); n = s.ult; q = [z.id for z in it.optional_vars.elts]
                for pn, va in zip(q[::2], q[1::2]):
                    if s.vars.get(va) is None: raise Err('variable ' + va)
                    s.guarda(va, (s.pin(n, pn, False), s.vars[va] if s.vars[va] != 'float' else 'float'))
                s.bloque(x.body)
            elif isinstance(x, ast.Expr):
                if isinstance(x.value, ast.Constant): continue
                s.call(x.value, True)
            else: raise Err('orden ' + ast.dump(x))
    def rama(s): return s.nodo('|IfThenElse')
    def todo(s, src):
        t = ast.parse(src); fs = [f for f in t.body if isinstance(f, ast.FunctionDef)]; ent = {}
        for f in fs:
            s.lin = f.lineno; k = [a.arg for a in f.args.args]; ev = f.decorator_list[0].value if f.decorator_list else None
            if ev is None:
                s.funs[f.name] = k
                for a in k:
                    if a not in s.vars: raise Err('declara el argumento ' + a)
            s.n = (s.n // 60 + 2) * 60; n = B.create_entry_point(s.g, ev or 'entry Custom|' + f.name, unreal.Vector2D(0, 220 * (s.n // 60)))
            if not n: raise Err('entrada ' + f.name)
            ent[f.name] = n
        B.compile_blueprint(s.bp)
        for f in fs:
            n = ent[f.name]; s.n = (s.n // 60 + 2) * 60; s.ab = [s.pin(n, 'then', False)]
            if f.decorator_list:
                for a in f.args.args: s.guarda(a.arg, (s.pin(n, a.arg.split('_')[-1], False), s.vars[a.arg]))
            s.bloque(f.body)
        return s.n
