import unreal, io, contextlib, traceback
D = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Guiones/'
o = io.StringIO()
with contextlib.redirect_stdout(o):
    for f in 'app.py'.split():
        try: exec(compile(open(D + f, encoding='utf8').read(), f, 'exec'), {'__name__': 'guion', 'D': D})
        except BaseException: print(traceback.format_exc())
open(D + 'uno.log', 'w', encoding='utf8').write(o.getvalue())
unreal.SystemLibrary.quit_editor()
