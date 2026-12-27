# Motor en espera: ejecuta los guiones que aparezcan en Guiones/cola y se cierra solo tras 15 min sin trabajo.
import unreal, os, time, traceback, io, contextlib
D = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Guiones/'; C = D + 'cola/'; os.makedirs(C, exist_ok=True)
for f in os.listdir(C): os.remove(C + f)
E_ = dict(t=time.time()); open(C + 'listo', 'w').write('1')
def tic(dt):
    fs = [f for f in os.listdir(C) if f.endswith('.py')]
    if not fs:
        if time.time() - E_['t'] > 900: unreal.SystemLibrary.quit_editor()
        return
    f = fs[0]; src = open(C + f, encoding='utf8').read(); os.remove(C + f); o = io.StringIO()
    with contextlib.redirect_stdout(o):
        try: exec(compile(src, f, 'exec'), {'__name__': 'guion', 'D': D})
        except SystemExit: pass
        except BaseException: print(traceback.format_exc())
    open(C + f[:-3] + '.tmp', 'w', encoding='utf8').write(o.getvalue()); os.replace(C + f[:-3] + '.tmp', C + f[:-3] + '.sal'); E_['t'] = time.time()
unreal.register_slate_post_tick_callback(tic)
