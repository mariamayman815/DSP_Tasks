"""DSP Studio - dark multi-page signal processing application."""
import os, matplotlib, subprocess, sys, tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / f"Task_{i}") for i in range(1, 7)]
import Task2, Task3, Task4, Task5, Task6

BG, PANEL, FIELD, FG, MUTED, ACCENT = "#0a1114", "#111c20", "#1a2a30", "#e6f1f1", "#87a0a6", "#0e8f8a"
matplotlib.rcParams.update({
    "font.size": 8, "figure.facecolor": PANEL, "axes.facecolor": PANEL, "axes.edgecolor": "#2b424a",
    "text.color": FG, "axes.labelcolor": FG, "xtick.color": MUTED, "ytick.color": MUTED,
    "grid.color": "#2b424a", "axes.prop_cycle": matplotlib.cycler(color=["#2dd4bf", "#fbbf24", "#ff8fab"])})

library = {}   # name -> (indices, samples); shared by all pages


def aligned(a, b):
    """Put two signals on the same index axis (missing samples = 0)."""
    n = sorted(set(a[0]) | set(b[0]))
    da, db = dict(zip(*a)), dict(zip(*b))
    return n, [da.get(i, 0) for i in n], [db.get(i, 0) for i in n]


ICONS = [("∿", "#2dd4bf"), ("±", "#fbbf24"), ("▤", "#fb7185"), ("ƒ", "#60a5fa"),
         ("⇆", "#a3e635"), ("≈", "#f472b6"), ("▽", "#fb923c"), ("✓", "#34d399")]


def heading(parent, text, color):
    tk.Label(parent, text=text, bg=PANEL, fg=color, font=("Segoe UI", 9, "bold")).pack(
        anchor="w", pady=(4, 6))


class Page(ttk.Frame):
    """Colored header + control card + plot card + values card."""
    def __init__(self, app, title, inputs=("Signal",), params=(), ops=()):
        super().__init__(app.body)
        app.add(self, title)
        self.result, self.boxes, self.vars = None, [], {}
        icon, color = ICONS[len(app.pages) - 1]
        self.color = color
        style = f"P{len(app.pages)}.TButton"
        st = ttk.Style(self)
        st.configure(style, background=FIELD, foreground=FG, anchor="w", padding=(12, 5))
        st.map(style, background=[("active", color)], foreground=[("active", BG)])

        tk.Frame(self, bg=color, height=4).pack(fill="x")
        head = tk.Frame(self, bg=PANEL, padx=16, pady=8); head.pack(fill="x")
        tk.Label(head, text=icon, bg=PANEL, fg=color, font=("Segoe UI", 22), width=2).pack(side="left")
        tk.Label(head, text=title, bg=PANEL, fg=FG, font=("Segoe UI", 18, "bold")).pack(side="left", padx=10)
        ttk.Button(head, text="⌂  Home", style=style, command=app.home.tkraise).pack(side="right")

        side = ttk.Frame(self, style="Panel.TFrame", padding=12)
        side.pack(side="left", fill="y", padx=(14, 7), pady=14)
        if inputs or params:
            heading(side, "INPUT", color)
        for label in inputs:
            ttk.Label(side, text=label, style="Panel.TLabel").pack(anchor="w")
            box = ttk.Combobox(side, state="readonly", width=32, postcommand=self.refresh)
            box.pack(fill="x", pady=(2, 6)); self.boxes.append(box)
        form = ttk.Frame(side, style="Panel.TFrame"); form.pack(fill="x")
        form.columnconfigure((0, 1), weight=1, uniform="f")
        for i, (name, default) in enumerate(params):
            cell = ttk.Frame(form, style="Panel.TFrame")
            cell.grid(row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)
            ttk.Label(cell, text=name.replace(" (empty = use levels)", " (optional)"),
                      style="Panel.TLabel").pack(anchor="w")
            self.vars[name] = tk.StringVar(value=default)
            if name == "Type":
                field = ttk.Combobox(cell, textvariable=self.vars[name], state="readonly",
                                     values=Task6.FILTER_TYPES, width=12)
            else:
                field = ttk.Entry(cell, textvariable=self.vars[name], width=12)
            field.pack(fill="x")
        heading(side, "ACTIONS", color)
        for text, command in ops:
            ttk.Button(side, text="▸  " + text, style=style,
                       command=lambda c=command: self.run(c)).pack(fill="x", pady=1)
        if inputs:
            row = ttk.Frame(side, style="Panel.TFrame"); row.pack(fill="x", pady=(10, 0))
            for text, command in (("↗ Reuse result", self.keep), ("⤓ Save result", self.save)):
                ttk.Button(row, text=text, style=style, command=lambda c=command: self.run(c)).pack(
                    side="left", fill="x", expand=True, padx=1)
        self.info = ttk.Label(side, wraplength=260, style="Info.TLabel", foreground=color)
        self.info.pack(anchor="w", pady=6)

        values = ttk.Frame(self, style="Panel.TFrame", padding=10)
        values.pack(side="right", fill="both", expand=not inputs, padx=(7, 14), pady=14)
        heading(values, "VALUES" if inputs else "REPORT", color)
        self.text = tk.Text(values, width=28, bg=PANEL, fg=FG, insertbackground=FG, relief="flat",
                            highlightthickness=0, font=("Consolas", 10))
        self.text.pack(fill="both", expand=True)

        self.fig = Figure(figsize=(6, 4), layout="constrained")
        if inputs:
            plot = ttk.Frame(self, style="Panel.TFrame", padding=10)
            plot.pack(fill="both", expand=True, padx=7, pady=14)
            heading(plot, "PLOT", color)
            self.canvas = FigureCanvasTkAgg(self.fig, plot)
            bar = NavigationToolbar2Tk(self.canvas, plot, pack_toolbar=False)
            bar.configure(background=FG); bar.update()
            bar.pack(side="bottom", fill="x")
            self.canvas.get_tk_widget().configure(bg=PANEL, highlightthickness=0)
            self.canvas.get_tk_widget().pack(fill="both", expand=True)
        else:
            self.canvas = FigureCanvasTkAgg(self.fig, self)

    def refresh(self):
        for box in self.boxes:
            box["values"] = list(library)

    def run(self, command):
        try:
            with matplotlib.rc_context({"axes.prop_cycle": matplotlib.cycler(color=[self.color])}):
                command() if command in (self.keep, self.save) else command(self)
        except Exception as error:
            messagebox.showerror("Error", str(error))

    def sig(self, k=0):
        name = self.boxes[k].get()
        if name not in library:
            raise ValueError("Load a signal first, then select it from the list")
        return library[name]

    def num(self, name, kind=float):
        return kind(self.vars[name].get())

    def show(self, plots, table=None, info=""):
        """plots: list of (title, x, y); the last one is the saved result."""
        self.fig.clear()
        for row, (title, x, y) in enumerate(plots, 1):
            ax = self.fig.add_subplot(len(plots), 1, row)
            if len(x) <= 80:
                ax.stem(x, y)
            else:
                ax.plot(x, y)
            ax.set_title(title); ax.grid(alpha=.3)
        self.canvas.draw()
        self.result = (list(plots[-1][1]), list(plots[-1][2]))
        self.text.delete("1.0", "end")
        self.text.insert("end", table or "\n".join(f"{i:g}  {v:.6g}" for i, v in zip(*self.result)))
        self.info["text"] = info

    def keep(self):
        if not self.result:
            raise ValueError("No result yet")
        name = f"result_{len(library) + 1}"
        library[name] = self.result
        self.info["text"] = f"Added as {name}"

    def save(self):
        if not self.result:
            raise ValueError("No result yet")
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if path:
            Task6.SaveSignalFile(path, *self.result)


def load(page):
    for path in filedialog.askopenfilenames(filetypes=[("Text", "*.txt")]):
        data = Task3.ReadSignalFile(path)
        if not data[0]:
            raise ValueError(f"No samples found in {Path(path).name}")
        library[Path(path).name] = data
        page.refresh(); page.boxes[0].set(Path(path).name)
        display(page)

def display(p):
    n, x = p.sig()
    p.fig.clear()
    p.show([("Signal", n, x)])
    p.fig.clear()
    top, bottom = p.fig.subplots(2, 1)
    top.plot(n, x); top.set_title("Continuous")
    bottom.stem(n, x); bottom.set_title("Discrete")
    p.canvas.draw()

def unary(title, function):
    def op(p):
        n, x = p.sig()
        p.show([("Input", n, x), (title, n, function(p, x))])
    return op

def binary(title, function):
    def op(p):
        n, a, b = aligned(p.sig(0), p.sig(1))
        p.show([("A", n, a), ("B", n, b), (title, n, function(a, b))])
    return op

def timed(title, function):
    def op(p):
        n, x = p.sig()
        p.show([("Input", n, x), (title, *function(p, n, x))])
    return op

def quantize(p):
    n, x = p.sig()
    bits = p.vars["Bits (empty = use levels)"].get().strip()
    levels = 2 ** int(bits) if bits else p.num("Levels", int)
    k, code, q, err = Task2.Quantization(x, levels)
    table = "interval code quantized error\n" + "\n".join(
        f"{a} {b} {c:.3f} {d:.3f}" for a, b, c, d in zip(k, code, q, err))
    p.show([("Input", n, x), ("Error", n, err), ("Quantized", n, q)], table,
           f"Mean squared error: {sum(e * e for e in err) / len(err):.6g}")

def spectrum(p, components):
    p.components = components
    f, amp, phase, dominant = Task3.AnalyzeDFT(components, p.num("Fs (Hz)"))
    k = list(range(len(components)))
    table = "k  Hz  |X|  phase\n" + "\n".join(
        f"{i}  {f[i]:g}  {abs(c):.6g}  {phase[i]:.6g}" for i, c in enumerate(components))
    p.show([("Phase (rad) vs Hz", f, phase), ("Normalized amplitude vs Hz", f, amp)], table,
           "Dominant (> 0.5): " + ", ".join(f"{d['frequency']:g} Hz" for d in dominant))
    p.result = (k, [abs(c) for c in components])

def dft(p):
    spectrum(p, Task3.DFT(p.sig()[1]))

def load_polar(p):
    path = filedialog.askopenfilename()
    if not path:
        return
    parts = []
    for line in Path(path).read_text().splitlines()[3:]:
        v = line.replace(",", " ").replace("f", "").split()
        if len(v) == 2:
            parts.append(Task3.CreateComplexComponent(float(v[0]), float(v[1])))
    spectrum(p, parts)

def current(p):
    if not getattr(p, "components", None):
        raise ValueError("Run DFT or load amplitude/phase first")
    return list(p.components)

def modify(kind):
    def op(p):
        spectrum(p, Task3.ModifyAmplitudeAndPhase(
            current(p), p.num("Component k", int), kind, p.num("New value")))
    return op

def idft(p):
    x = [v.real for v in Task3.IDFT(current(p))]
    p.show([("Reconstructed signal", list(range(len(x))), x)])

def freq_dc(p):
    spectrum(p, Task3.RemoveDC(current(p)))

def convolve(p):
    a, b = p.sig(0), p.sig(1)
    p.show([("A", *a), ("B", *b), ("A * B", *Task6.Convolution(*a, *b))])

def correlate(kind):
    def op(p):
        a = p.sig(0)[1]
        if kind == "auto":
            out = Task5.NormalizedAutoCorrelation(a)
        else:
            f = Task5.NormalizedCrossCorrelation if kind == "cross" else Task5.PeriodicCrossCorrelation
            out = f(a, p.sig(1)[1])
        p.show([(f"{kind} correlation", *out)])
    return op

def delay(p):
    a, b, ts = p.sig(0)[1], p.sig(1)[1], p.num("Ts (s)")
    j, seconds = Task5.TimeDelayAnalysis(a, b, ts)
    correlate("cross" if len(a) == len(b) else "periodic")(p)
    p.info["text"] = f"Lag j = {j}, delay = {seconds:g} s"

def design(p):
    def opt(name):
        value = p.vars[name].get().strip()
        return float(value) if value else None
    n, h, window, N = Task6.DesignFIR(
        p.vars["Type"].get(), p.num("FS"), p.num("Stop attenuation (dB)"),
        p.num("Transition band"), opt("FC"), opt("F1"), opt("F2"))
    p.filter = (n, h)
    p.show([("Coefficients h(n)", n, h)], info=f"Window: {window}, N = {N}")

def apply_fir(p):
    design(p)
    x = p.sig()
    p.show([("Input", *x), ("h(n)", *p.filter), ("Filtered", *Task6.ApplyFIR(*x, *p.filter))],
           info=p.info["text"])

def load_specs(p):
    path = filedialog.askopenfilename()
    if not path:
        return
    s = Task6.ReadFilterSpecifications(path)
    keys = {"Type": "filtertype", "FS": "fs", "Stop attenuation (dB)": "stopbandattenuation",
            "Transition band": "transitionband", "FC": "fc", "F1": "f1", "F2": "f2"}
    found = {k.lower().replace(" ", ""): v for k, v in s.items()}
    for field, key in keys.items():
        value = str(found.get(key, ""))
        if field == "Type":
            value = next((t for t in Task6.FILTER_TYPES if t.lower().replace(" ", "") == value.lower().replace(" ", "")), value)
        p.vars[field].set(value)

TESTS = {"Basic operations": "Task_1/Solution.py", "Arithmetic and quantization": "Task_2/Task2.py",
         "Frequency analysis": "Task_3/TaskTests.py", "Time domain": "Task_4/Task4.py",
         "Correlation": "Task_5/Task5.py", "FIR filters": "Task_6/Task6.py"}

def run_tests(p):
    p.text.delete("1.0", "end")
    for title, script in TESTS.items():
        path = ROOT / script
        # Some old test code opens D:\\DSP_Tasks\\... : redirect those to this folder
        boot = f"""import builtins, os, runpy, sys
_open = builtins.open
def _redirect(f, *a, **k):
    if str(f).startswith('D:\\\\DSP_Tasks'):
        f = os.path.join({str(ROOT)!r}, *str(f).split(chr(92))[2:])
    return _open(f, *a, **k)
builtins.open = _redirect
sys.path.insert(0, {str(path.parent)!r})
runpy.run_path({str(path)!r}, run_name='__main__')"""
        done = subprocess.run([sys.executable, "-c", boot], cwd=path.parent,
                              capture_output=True, text=True, encoding="utf-8", timeout=120,
                              env={**os.environ, "MPLBACKEND": "Agg", "PYTHONIOENCODING": "utf-8"})
        lines = [l for l in done.stdout.splitlines() if "pass" in l.lower() or "fail" in l.lower()]
        if done.returncode:
            lines.append("ERROR:\n" + done.stderr[-1500:])
        p.text.insert("end", f"\n● {title}\n   " + "\n   ".join(lines) + "\n")
        p.update()


SAMPLES = [  # loaded at start-up; the tuples follow the order of the pages
    ("Task_1/input/Signal1.txt",),
    ("Task_1/input/Signal1.txt", "Task_1/input/Signal2.txt"),
    ("Task_2/Quantization/Quan1_input.txt",),
    ("Task_3/TestCases3/Test Cases/DFT/input_Signal_DFT.txt",),
    ("Task_4/TestCases/Convolution/Input_conv_Sig1.txt", "Task_4/TestCases/Convolution/Input_conv_Sig2.txt"),
    ("Task_5/Point1 Correlation/Corr_input signal1.txt", "Task_5/Point1 Correlation/Corr_input signal2.txt"),
    ("Task_6/FIR test cases/Testcase 2/ecg400.txt",)]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DSP Studio"); self.geometry("1280x780"); self.minsize(1100, 720)
        self.configure(bg=BG)
        self.style_widgets()
        self.body = ttk.Frame(self); self.body.pack(fill="both", expand=True)
        self.body.rowconfigure(0, weight=1); self.body.columnconfigure(0, weight=1)
        self.pages = []
        self.home = ttk.Frame(self.body); self.home.grid(row=0, column=0, sticky="nsew")
        hero = ttk.Frame(self.home, style="Panel.TFrame", width=360)
        hero.pack(side="left", fill="y"); hero.pack_propagate(False)
        text = ttk.Frame(hero, style="Panel.TFrame"); text.place(x=40, rely=.5, anchor="w")
        for line, size, color in (("∿∿∿", 40, "#2dd4bf"), ("DSP", 54, FG), ("Studio", 38, "#fbbf24"),
                                  ("Signals, spectra and filters\nin one place.", 12, MUTED)):
            tk.Label(text, text=line, bg=PANEL, fg=color, justify="left",
                     font=("Segoe UI", size, "bold" if size > 12 else "normal")).pack(anchor="w")
        self.cards = ttk.Frame(self.home, padding=36)
        self.cards.pack(side="left", fill="both", expand=True)
        self.cards.columnconfigure((0, 1), weight=1, uniform="c")
        self.cards.rowconfigure((0, 1, 2, 3), weight=1, uniform="r")
        Page(self, "Signals", ops=[("Load signal files", load), ("Display", display)])
        Page(self, "Arithmetic", ("Signal A", "Signal B"),
             [("Constant", "5"), ("Min", "-1"), ("Max", "1")], [
            ("A + B", binary("A + B", lambda a, b: [i + j for i, j in zip(a, b)])),
            ("A - B", binary("A - B", Task2.Subtraction)),
            ("A x constant", unary("Scaled", lambda p, x: [v * p.num("Constant") for v in x])),
            ("Square A", unary("Squared", lambda p, x: Task2.Squaring(x))),
            ("Normalize A", unary("Normalized", lambda p, x: Task2.Normalization(x, p.num("Min"), p.num("Max")))),
            ("Accumulate A", unary("Accumulated", lambda p, x: Task2.Accumulation(x)))])
        Page(self, "Quantization", params=[("Levels", "4"), ("Bits (empty = use levels)", "")],
             ops=[("Quantize", quantize)])
        Page(self, "Frequency", params=[("Fs (Hz)", "8"), ("Component k", "1"), ("New value", "1")], ops=[
            ("DFT", dft), ("Load amplitude/phase file", load_polar), ("Modify amplitude", modify("amplitude")),
            ("Modify phase", modify("phase")), ("Remove DC (frequency)", freq_dc), ("IDFT", idft)])
        Page(self, "Time Domain", ("Signal A", "Signal B (convolution)"),
             [("Window size", "3"), ("k (shift)", "500")], [
            ("Moving average", timed("Average", lambda p, n, x: Task4.MovingAverage(x, p.num("Window size", int)))),
            ("First derivative", timed("1st derivative", lambda p, n, x: Task4.FirstDerivative(n, x))),
            ("Second derivative", timed("2nd derivative", lambda p, n, x: Task4.SecondDerivative(n, x))),
            ("Shift (delay/advance)", timed("Shifted", lambda p, n, x: Task4.ShiftSignal(n, x, p.num("k (shift)", int)))),
            ("Fold", timed("Folded", lambda p, n, x: Task4.FoldSignal(n, x))),
            ("Fold then shift", timed("Shifted folded", lambda p, n, x: Task4.ShiftFoldedSignal(n, x, p.num("k (shift)", int)))),
            ("Remove DC (time)", unary("No DC", lambda p, x: Task4.RemoveDC(x))),
            ("Convolve A * B", convolve)])
        Page(self, "Correlation", ("Signal 1", "Signal 2"), [("Ts (s)", "0.01")], [
            ("Normalized cross", correlate("cross")), ("Auto (signal 1)", correlate("auto")),
            ("Periodic cross", correlate("periodic")), ("Time delay analysis", delay)])
        Page(self, "FIR Filters", params=[
            ("Type", "Low pass"), ("FS", "8000"), ("Stop attenuation (dB)", "50"),
            ("Transition band", "500"), ("FC", "1500"), ("F1", ""), ("F2", "")], ops=[
            ("Load specifications", load_specs), ("Design filter", design), ("Design + filter signal", apply_fir)])
        Page(self, "Self Check", (), ops=[("Run all checks", run_tests)])
        for page, files in zip(self.pages, SAMPLES):
            for box, file in zip(page.boxes, files):
                path = ROOT / file
                if path.exists():
                    library[path.name] = Task3.ReadSignalFile(path)
                    box.set(path.name)
        for page in self.pages:
            page.refresh()
        self.home.tkraise()

    def add(self, page, title):
        """Stack the page and create its card on the home screen."""
        page.grid(row=0, column=0, sticky="nsew")
        about = {"Signals": "Load and display", "Arithmetic": "Add, scale, normalize",
                 "Quantization": "Levels, bits, error", "Frequency": "DFT and IDFT",
                 "Time Domain": "Shift, fold, convolve", "Correlation": "Similarity and delay",
                 "FIR Filters": "Design and filter", "Self Check": "Verify the results"}[title]
        i = len(self.pages)
        icon, color = ICONS[i]
        card = tk.Frame(self.cards, bg=PANEL, cursor="hand2")
        card.grid(row=i // 2, column=i % 2, sticky="nsew", padx=8, pady=8)
        tk.Frame(card, bg=color, width=6).pack(side="left", fill="y")
        badge = tk.Label(card, text=icon, bg=PANEL, fg=color, width=3, font=("Segoe UI", 26))
        badge.pack(side="left", padx=8)
        words = tk.Frame(card, bg=PANEL); words.pack(side="left")
        name = tk.Label(words, text=title, bg=PANEL, fg=FG, font=("Segoe UI", 15, "bold"))
        note = tk.Label(words, text=about, bg=PANEL, fg=MUTED, font=("Segoe UI", 10))
        name.pack(anchor="w"); note.pack(anchor="w")
        parts = (card, badge, words, name, note)
        def paint(bg):
            for w in parts:
                w.configure(bg=bg)
        for w in parts:
            w.bind("<Button-1>", lambda e: page.tkraise())
        card.bind("<Enter>", lambda e: paint(FIELD))
        card.bind("<Leave>", lambda e: paint(PANEL))
        self.pages.append(page)

    def style_widgets(self):
        st = ttk.Style(self); st.theme_use("clam")
        st.configure(".", background=BG, foreground=FG, fieldbackground=FIELD, bordercolor=FIELD,
                     lightcolor=FIELD, darkcolor=FIELD, insertcolor=FG, arrowcolor=FG,
                     font=("Segoe UI", 10))
        st.configure("Panel.TFrame", background=PANEL)
        st.configure("Panel.TLabel", background=PANEL, foreground=MUTED)
        st.configure("Info.TLabel", background=PANEL, foreground="#fbbf24")
        st.configure("Muted.TLabel", foreground=MUTED, font=("Segoe UI", 12))
        st.configure("Title.TLabel", font=("Segoe UI", 18, "bold"))
        st.configure("Hero.TLabel", font=("Segoe UI", 34, "bold"))
        st.configure("TButton", background=FIELD, padding=(8, 6), borderwidth=0)
        st.map("TButton", background=[("active", "#263c44")])
        st.configure("Accent.TButton", background=ACCENT, foreground="white")
        st.map("Accent.TButton", background=[("active", "#14aba5")])
        st.map("TCombobox", fieldbackground=[("readonly", FIELD)], foreground=[("readonly", FG)])
        self.option_add("*TCombobox*Listbox.background", FIELD)
        self.option_add("*TCombobox*Listbox.foreground", FG)


if __name__ == "__main__":
    App().mainloop()