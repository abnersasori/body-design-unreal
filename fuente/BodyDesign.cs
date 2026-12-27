using System; using System.Drawing; using System.IO; using System.Windows.Forms; using System.Threading.Tasks;
using Microsoft.Web.WebView2.Core; using Microsoft.Web.WebView2.WinForms;
[assembly: System.Reflection.AssemblyTitle("Body Design")] [assembly: System.Reflection.AssemblyProduct("Body Design")]
class Ventana : Form {
  readonly WebView2 v = new WebView2(); readonly string prueba; FormBorderStyle b0; bool lleno;
  protected override bool ShowWithoutActivation { get { return prueba != null; } }
  protected override CreateParams CreateParams { get { var c = base.CreateParams; if (prueba != null) c.ExStyle |= 0x08000080; return c; } }
  public Ventana(string p) {
    prueba = p; Text = "Body Design"; BackColor = Color.White; MinimumSize = new Size(900, 600); ClientSize = new Size(1400, 860);
    try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
    if (p != null) { ShowInTaskbar = false; StartPosition = FormStartPosition.Manual; Location = new Point(-32000, -32000); }
    else { StartPosition = FormStartPosition.CenterScreen; WindowState = FormWindowState.Maximized; }
    v.Dock = DockStyle.Fill; Controls.Add(v); Load += async (s, e) => { try { await Abre(); } catch (Exception x) { if (prueba != null) { File.WriteAllText(prueba + ".txt", x.ToString()); Close(); } else { MessageBox.Show("No se pudo abrir el visor.\n\n" + x.Message, "Body Design"); Close(); } } };
  }
  async Task Abre() {
    string dir = AppDomain.CurrentDomain.BaseDirectory, datos = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Body Design");
    if (prueba != null) datos = Path.Combine(Path.GetTempPath(), "BodyDesignPrueba");
    var o = new CoreWebView2EnvironmentOptions("--force_high_performance_gpu --ignore-gpu-blocklist" + (prueba != null ? " --mute-audio --disable-features=CalculateNativeWinOcclusion --disable-backgrounding-occluded-windows" : ""));
    await v.EnsureCoreWebView2Async(await CoreWebView2Environment.CreateAsync(null, datos, o));
    var w = v.CoreWebView2; w.SetVirtualHostNameToFolderMapping("body.design", Path.Combine(dir, "visor"), CoreWebView2HostResourceAccessKind.Allow);
    w.Settings.IsStatusBarEnabled = false; w.Settings.IsZoomControlEnabled = false; w.Settings.AreDefaultContextMenusEnabled = false;
    w.NewWindowRequested += (s, e) => { e.Handled = true; Fuera(e.Uri); };
    w.NavigationStarting += (s, e) => { if (!e.Uri.StartsWith("https://body.design/")) { e.Cancel = true; Fuera(e.Uri); } };
    v.KeyDown += (s, e) => { if (e.KeyCode == Keys.F11) { Pantalla(); e.Handled = true; } };
    w.Navigate("https://body.design/index.html"); if (prueba != null) await Prueba();
  }
  void Fuera(string u) { if (prueba == null && u.StartsWith("https://")) System.Diagnostics.Process.Start(u); }
  void Pantalla() { lleno = !lleno; if (lleno) { b0 = FormBorderStyle; WindowState = FormWindowState.Normal; FormBorderStyle = FormBorderStyle.None; WindowState = FormWindowState.Maximized; } else FormBorderStyle = b0; }
  async Task Prueba() {
    string r = ""; for (int i = 0; i < 80; i++) { await Task.Delay(400); if (await v.ExecuteScriptAsync("!!window.READY") == "true") { r = "listo en " + (i * .4) + " s\n"; break; } }
    r += await v.ExecuteScriptAsync("(()=>{const x=V.R.getContext(),e=x.getExtension('WEBGL_debug_renderer_info');return x.getParameter(e.UNMASKED_RENDERER_WEBGL)+' piezas '+V.ALL.length})()") + "\n";
    await v.ExecuteScriptAsync("window.__m=0;document.getElementById('msan').click();setTimeout(()=>{let n=0,t=performance.now();const f=()=>++n<40?requestAnimationFrame(f):window.__m=(performance.now()-t)/40;f()},2000)"); await Task.Delay(5000);
    r += "sangre ms por cuadro " + await v.ExecuteScriptAsync("window.__m") + "\n"; using (var f = File.Create(prueba)) await v.CoreWebView2.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png, f);
    File.WriteAllText(prueba + ".txt", r); Close();
  }
}
static class Inicio { [System.Runtime.InteropServices.DllImport("user32")] static extern bool SetForegroundWindow(IntPtr h); [System.Runtime.InteropServices.DllImport("user32")] static extern bool IsIconic(IntPtr h); [System.Runtime.InteropServices.DllImport("user32")] static extern bool ShowWindow(IntPtr h, int c);
 [STAThread] static void Main(string[] a) {
  bool n; string p = a.Length > 1 && a[0] == "--prueba" ? a[1] : null; using (var m = new System.Threading.Mutex(true, p == null ? "BodyDesign" : "BodyDesignPrueba", out n)) { if (!n) { foreach (var q in System.Diagnostics.Process.GetProcessesByName("Body Design")) if (q.MainWindowHandle != IntPtr.Zero) { if (IsIconic(q.MainWindowHandle)) ShowWindow(q.MainWindowHandle, 9); SetForegroundWindow(q.MainWindowHandle); } return; } Application.EnableVisualStyles(); Application.Run(new Ventana(p)); } } }
