# Prueba la app con clics de Windows de verdad en un escritorio aparte e invisible: no se ve, no quita el foco ni mueve el ratón del usuario.
import ctypes as C, ctypes.wintypes as W, sys, time, subprocess
u = C.WinDLL('user32', use_last_error=True); k = C.WinDLL('kernel32', use_last_error=True); exe = sys.argv[1]
u.CreateDesktopW.restype = W.HANDLE; u.CreateDesktopW.argtypes = [W.LPCWSTR, C.c_void_p, C.c_void_p, W.DWORD, W.DWORD, C.c_void_p]; h = u.CreateDesktopW('BodyPrueba', None, None, 0, 0x10000000, None); assert h, C.get_last_error()
class SI(C.Structure): _fields_ = [('cb', W.DWORD), ('r', W.LPWSTR), ('desk', W.LPWSTR), ('t', W.LPWSTR)] + [(n, W.DWORD) for n in 'x y w h a b c fl'.split()] + [('sw', W.WORD), ('r2', W.WORD), ('p', C.c_void_p), ('i', W.HANDLE), ('o', W.HANDLE), ('e', W.HANDLE)]
class PI(C.Structure): _fields_ = [('hp', W.HANDLE), ('ht', W.HANDLE), ('pid', W.DWORD), ('tid', W.DWORD)]
s = SI(); s.cb = C.sizeof(s); s.desk = 'WinSta0\\BodyPrueba'; p = PI(); t0 = time.time()
cmd = C.create_unicode_buffer('"%s" -nosound -unattended -TrazaBody -NoVerifyGC %s' % (exe, ' '.join(sys.argv[2:]))); assert k.CreateProcessW(None, cmd, None, None, False, 0x08000000, None, None, C.byref(s), C.byref(p)), C.get_last_error()
V = []; CB = C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM); pids = {p.pid}
def cada(w, _):
    q = W.DWORD(); u.GetWindowThreadProcessId(W.HWND(w), C.byref(q)); b = C.create_unicode_buffer(200); u.GetClassNameW(W.HWND(w), b, 200); r = W.RECT(); u.GetClientRect(W.HWND(w), C.byref(r)); t = C.create_unicode_buffer(200); u.GetWindowTextW(W.HWND(w), t, 200); V.append((w, b.value, t.value, r.right, r.bottom, q.value)); return True
u.EnumDesktopWindows.argtypes = [W.HANDLE, CB, W.LPARAM]
def abiertas(): V.clear(); u.EnumDesktopWindows(h, CB(cada), 0); return [v for v in V if v[1] == 'UnrealWindow' and v[3] > 600]
u.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
try:
    v = None
    while time.time() - t0 < 40 and not v: time.sleep(.3); v = (abiertas() or [None])[0]
    print('ventana', v, 'a los', round(time.time() - t0, 1), 's'); time.sleep(9)
    v = abiertas()[0]; w, a, b = v[0], v[3], v[4]; print('tamaño', a, b)
    def clic(x, y, n=1):
        L = (int(y * b) << 16) | int(x * a)
        for _ in range(n): u.PostMessageW(w, 0x200, 0, L); time.sleep(.05); u.PostMessageW(w, 0x201, 1, L); time.sleep(.08); u.PostMessageW(w, 0x202, 0, L); time.sleep(.12)
    clic(.555, .29); time.sleep(1); clic(.583, .205, 2); time.sleep(1); clic(.118, .078); time.sleep(1.5); clic(.06, .331); time.sleep(1); clic(.278, .112); time.sleep(1); clic(.365, .112); time.sleep(1); clic(.1, .92); time.sleep(1); u.PostMessageW(w, 0x10, 0, 0); time.sleep(.1); k.WaitForSingleObject(p.hp, 12000)
finally:
    vivo = k.WaitForSingleObject(p.hp, 0) == 258
    print('se cerró sola' if not vivo else 'la cierro yo')
    if vivo: subprocess.run(['taskkill', '/T', '/F', '/PID', str(p.pid)], creationflags=0x08000000, capture_output=True)
    u.CloseDesktop(W.HANDLE(h))
