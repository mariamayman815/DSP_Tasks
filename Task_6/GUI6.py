
import math
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None


# ---------- Signal processing ----------

def read_signal(path):
    """Read index/sample pairs, skipping headers and non-numeric lines."""
    indices, samples = [], []
    with open(path, "r", encoding="utf-8-sig") as stream:
        for line in stream:
            parts = line.replace(",", " ").split()
            if len(parts) != 2:
                continue
            try:
                index = int(float(parts[0]))
                sample = float(parts[1])
            except ValueError:
                continue
            indices.append(index)
            samples.append(sample)
    if not samples:
        raise ValueError("No index/sample pairs found in the selected file.")
    return indices, samples


# name, max stop-band attenuation (dB), transition width * N
WINDOWS = [
    ("Rectangular", 21, 0.9),
    ("Hanning", 44, 3.1),
    ("Hamming", 53, 3.3),
    ("Blackman", 74, 5.5),
]
FILTER_TYPES = ["Low pass", "High pass", "Band pass", "Band stop"]


def choose_window(attenuation):
    for name, limit, factor in WINDOWS:
        if attenuation <= limit:
            return name, factor
    raise ValueError("Stop-band attenuation above 74 dB is not supported.")


def window_value(name, n, N):
    if name == "Rectangular":
        return 1.0
    if name == "Hanning":
        return 0.5 + 0.5 * math.cos(2 * math.pi * n / N)
    if name == "Hamming":
        return 0.54 + 0.46 * math.cos(2 * math.pi * n / N)
    return (0.42 + 0.5 * math.cos(2 * math.pi * n / (N - 1))
            + 0.08 * math.cos(4 * math.pi * n / (N - 1)))


def _lowpass_term(f, n):
    if n == 0:
        return 2 * f
    w = 2 * math.pi * f
    return 2 * f * math.sin(n * w) / (n * w)


def ideal_response(kind, n, f1, f2):
    delta = 1 if n == 0 else 0
    if kind == "Low pass":
        return _lowpass_term(f1, n)
    if kind == "High pass":
        return delta - _lowpass_term(f1, n)
    band = _lowpass_term(f2, n) - _lowpass_term(f1, n)
    return band if kind == "Band pass" else delta - band


def design_fir(kind, fs, attenuation, transition, fc=None, f1=None, f2=None):
    """Returns indices, coefficients, window name, N, adjusted (f1, f2)."""
    if fs <= 0 or transition <= 0:
        raise ValueError("Sampling frequency and transition band must be positive.")
    half = transition / 2.0
    if kind in ("Low pass", "High pass"):
        if fc is None or fc <= 0:
            raise ValueError("Cut-off frequency must be positive.")
        a = (fc + (half if kind == "Low pass" else -half)) / fs
        b = None
    else:
        if f1 is None or f2 is None or not 0 < f1 < f2:
            raise ValueError("Band edges must satisfy 0 < F1 < F2.")
        sign = -1 if kind == "Band pass" else 1
        a, b = (f1 + sign * half) / fs, (f2 - sign * half) / fs
    if a <= 0 or (b if b is not None else a) >= 0.5:
        raise ValueError("Adjusted edge frequencies must lie between 0 and FS/2.")

    name, factor = choose_window(attenuation)
    N = math.ceil(round(factor / (transition / fs), 9))
    if N % 2 == 0:
        N += 1                       # type-1 filter: odd length, symmetric

    h = (N - 1) // 2
    indices = list(range(-h, h + 1))
    coefficients = [ideal_response(kind, n, a, b) * window_value(name, n, N)
                    for n in indices]
    return indices, coefficients, name, N, (a, b)


def convolution(indices_a, samples_a, indices_b, samples_b):
    start = indices_a[0] + indices_b[0]
    out = [0.0] * (len(samples_a) + len(samples_b) - 1)
    for i, x in enumerate(samples_a):
        for j, h in enumerate(samples_b):
            out[i + j] += x * h
    return list(range(start, start + len(out))), out


# ---------- Application ----------

class DSPTaskSix:
    BG = "#f5f0e8"
    CARD = "#ffffff"
    INK = "#26324a"
    MUTED = "#7b8497"
    ACCENT = "#e8613c"
    ACCENT_HOVER = "#cf4f2b"
    LINE = "#e3dccf"
    SOFT = "#fbe9e2"

    def __init__(self, root):
        self.root = root
        self.root.title("FIR Filter Designer — DSP Task 6")
        self.root.geometry("1100x740")
        self.root.minsize(940, 640)
        self.root.configure(bg=self.BG)

        self.indices, self.samples = [], []
        self.filter_indices, self.coefficients = [], []
        self.out_indices, self.out_samples = [], []
        self.view = "coefficients"          # which sequence the table shows

        self._style()
        self._build_title()
        self._build_controls()
        self._build_results()
        self._build_status()
        self._refresh_type()

    # ----- helpers -----
    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", padding=5, fieldbackground=self.CARD)
        style.configure(
            "Treeview", background=self.CARD, fieldbackground=self.CARD,
            foreground=self.INK, rowheight=28, borderwidth=0,
            font=("Consolas", 10))
        style.configure(
            "Treeview.Heading", background=self.INK, foreground="white",
            font=("Helvetica", 10, "bold"), padding=7, relief="flat")
        style.map("Treeview", background=[("selected", self.SOFT)],
                  foreground=[("selected", self.INK)])

    def _card(self, parent):
        return tk.Frame(parent, bg=self.CARD, highlightthickness=1,
                        highlightbackground=self.LINE)

    def _label(self, parent, text, **kw):
        return tk.Label(parent, text=text, bg=kw.pop("bg", self.CARD),
                        fg=kw.pop("fg", self.INK),
                        font=kw.pop("font", ("Helvetica", 10)), **kw)

    def _button(self, parent, text, command, primary=False):
        bg = self.ACCENT if primary else self.CARD
        fg = "white" if primary else self.INK
        return tk.Button(
            parent, text=text, command=command, cursor="hand2",
            bg=bg, fg=fg,
            activebackground=self.ACCENT_HOVER if primary else self.SOFT,
            activeforeground="white" if primary else self.INK,
            relief="flat", bd=0, padx=16, pady=8,
            highlightthickness=0 if primary else 1,
            highlightbackground=self.LINE,
            font=("Helvetica", 10, "bold" if primary else "normal"))

    def _entry(self, parent, default="", width=10):
        entry = tk.Entry(parent, width=width, bg=self.BG, fg=self.INK,
                         relief="flat", font=("Consolas", 11),
                         highlightthickness=1, highlightbackground=self.LINE,
                         highlightcolor=self.ACCENT,
                         disabledbackground=self.LINE)
        entry.insert(0, default)
        return entry

    def _field(self, parent, title, default):
        col = tk.Frame(parent, bg=self.CARD)
        col.pack(side="left", padx=(0, 16))
        label = self._label(col, title, fg=self.MUTED,
                            font=("Helvetica", 8, "bold"))
        label.pack(anchor="w")
        entry = self._entry(col, default)
        entry.pack(anchor="w", pady=(4, 0), ipady=6)
        return label, entry

    # ----- layout -----
    def _build_title(self):
        bar = tk.Frame(self.root, bg=self.BG)
        bar.pack(fill="x", padx=26, pady=(20, 12))
        tk.Label(bar, text="FIR Filter Designer", bg=self.BG, fg=self.INK,
                 font=("Helvetica", 22, "bold")).pack(side="left")
        tk.Label(bar, text="DSP · Task 6", bg=self.BG, fg=self.ACCENT,
                 font=("Helvetica", 11, "bold")).pack(side="right", pady=(10, 0))

    def _build_controls(self):
        card = self._card(self.root)
        card.pack(fill="x", padx=26)

        # row 1: signal + type
        row1 = tk.Frame(card, bg=self.CARD)
        row1.pack(fill="x", padx=18, pady=(16, 8))

        col1 = tk.Frame(row1, bg=self.CARD)
        col1.pack(side="left", padx=(0, 26))
        self._label(col1, "INPUT SIGNAL", fg=self.MUTED,
                    font=("Helvetica", 8, "bold")).pack(anchor="w")
        self._button(col1, "Browse…", self.load_signal).pack(anchor="w", pady=(4, 3))
        self.signal_name = self._label(col1, "No file", fg=self.MUTED)
        self.signal_name.pack(anchor="w")

        col2 = tk.Frame(row1, bg=self.CARD)
        col2.pack(side="left", padx=(0, 26))
        self._label(col2, "FILTER TYPE", fg=self.MUTED,
                    font=("Helvetica", 8, "bold")).pack(anchor="w")
        self.filter_type = tk.StringVar(value=FILTER_TYPES[0])
        box = ttk.Combobox(col2, textvariable=self.filter_type, state="readonly",
                           values=FILTER_TYPES, width=14)
        box.pack(anchor="w", pady=(4, 0), ipady=3)
        box.bind("<<ComboboxSelected>>", self._refresh_type)

        self._button(row1, "Design & Filter", self.run,
                     primary=True).pack(side="right", ipadx=14)

        # row 2: specifications
        row2 = tk.Frame(card, bg=self.CARD)
        row2.pack(fill="x", padx=18, pady=(4, 16))
        _, self.fs = self._field(row2, "FS (Hz)", "8000")
        self.f1_label, self.f1 = self._field(row2, "FC (Hz)", "1500")
        self.f2_label, self.f2 = self._field(row2, "F2 (Hz)", "")
        _, self.attenuation = self._field(row2, "STOP ATTEN. δs (dB)", "50")
        _, self.transition = self._field(row2, "TRANSITION BAND (Hz)", "500")

    def _build_results(self):
        wrap = tk.Frame(self.root, bg=self.BG)
        wrap.pack(fill="both", expand=True, padx=26, pady=14)

        table_card = self._card(wrap)
        table_card.pack(side="left", fill="both", expand=True)
        head = tk.Frame(table_card, bg=self.CARD)
        head.pack(fill="x", padx=16, pady=(14, 8))
        self.table_title = self._label(head, "Coefficients h(n)",
                                       font=("Helvetica", 12, "bold"))
        self.table_title.pack(side="left")
        self.count_label = self._label(head, "0 values", fg=self.MUTED)
        self.count_label.pack(side="right")

        frame = tk.Frame(table_card, bg=self.CARD)
        frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.table = ttk.Treeview(frame, columns=("n", "value"), show="headings")
        self.table.heading("n", text="Index  n")
        self.table.heading("value", text="Value")
        self.table.column("n", width=100, anchor="center")
        self.table.column("value", width=240, anchor="center")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        side = tk.Frame(wrap, bg=self.BG, width=290)
        side.pack(side="left", fill="y", padx=(14, 0))
        side.pack_propagate(False)

        info = self._card(side)
        info.pack(fill="x")
        self._label(info, "DESIGN SUMMARY", fg=self.MUTED,
                    font=("Helvetica", 8, "bold")).pack(anchor="w", padx=16, pady=(14, 2))
        self.summary_value = self._label(info, "—", fg=self.ACCENT,
                                         font=("Helvetica", 22, "bold"))
        self.summary_value.pack(anchor="w", padx=16)
        self.summary_detail = self._label(
            info, "Fill the specifications\nand press Design & Filter",
            fg=self.MUTED, wraplength=250, justify="left")
        self.summary_detail.pack(anchor="w", padx=16, pady=(2, 14))

        self._button(side, "Show coefficients", self.show_coefficients).pack(fill="x")
        self._button(side, "Show filtered signal",
                     self.show_filtered).pack(fill="x", pady=(8, 0))
        self._button(side, "Plot filtered signal", self.plot).pack(fill="x", pady=(8, 0))
        self._button(side, "Save coefficients TXT",
                     self.export_coefficients).pack(fill="x", pady=(8, 0))
        self._button(side, "Save filtered signal TXT",
                     self.export_filtered).pack(fill="x", pady=(8, 0))
        self._button(side, "Clear", self.reset_output).pack(fill="x", pady=(8, 0))

    def _build_status(self):
        self.status = tk.Label(self.root, text="Enter the specifications to begin",
                               bg=self.BG, fg=self.MUTED, anchor="w",
                               font=("Helvetica", 9))
        self.status.pack(fill="x", padx=26, pady=(0, 12))

    # ----- behaviour -----
    def _refresh_type(self, _event=None):
        kind = self.filter_type.get()
        two_edges = kind in ("Band pass", "Band stop")
        self.f1_label.config(text="F1 (Hz)" if two_edges else "FC (Hz)")
        self.f2.config(state="normal")
        self.f2.delete(0, "end")
        if two_edges:
            self.f2_label.config(text="F2 (Hz)")
        else:
            self.f2_label.config(text="F2 (not needed)")
            self.f2.config(state="disabled")

    def load_signal(self):
        path = filedialog.askopenfilename(
            title="Select input signal",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            self.indices, self.samples = read_signal(path)
            self.signal_name.config(
                text=f"{Path(path).name} · {len(self.samples)} samples", fg=self.INK)
            self.status.config(text=f"Signal loaded: {Path(path).name}")
        except Exception as error:
            messagebox.showerror("Could not load signal", str(error))

    def _number(self, entry, name):
        try:
            return float(entry.get())
        except ValueError:
            raise ValueError(f"{name} must be a number.")

    def _show(self, title, indices, samples):
        self.table_title.config(text=title)
        self.table.delete(*self.table.get_children())
        for n, value in zip(indices, samples):
            self.table.insert("", "end", values=(n, f"{value:.10g}"))
        self.count_label.config(text=f"{len(samples)} values")

    def run(self):
        kind = self.filter_type.get()
        try:
            fs = self._number(self.fs, "FS")
            attenuation = self._number(self.attenuation, "Stop-band attenuation")
            transition = self._number(self.transition, "Transition band")
            first = self._number(self.f1, "FC" if kind in ("Low pass", "High pass") else "F1")
            if kind in ("Low pass", "High pass"):
                result = design_fir(kind, fs, attenuation, transition, fc=first)
            else:
                second = self._number(self.f2, "F2")
                result = design_fir(kind, fs, attenuation, transition,
                                    f1=first, f2=second)
        except (ValueError, ZeroDivisionError) as error:
            messagebox.showerror("Check your input", str(error))
            return

        self.filter_indices, self.coefficients, window, N, (a, b) = result
        edges = f"{a:.5f}" if b is None else f"{a:.5f} , {b:.5f}"
        self.summary_value.config(text=f"N = {N}")
        self.summary_detail.config(
            text=f"{window} window\nδs = {attenuation:g} dB\n"
                 f"normalized edge(s): {edges}")

        self.out_indices, self.out_samples = [], []
        if self.samples:
            self.out_indices, self.out_samples = convolution(
                self.indices, self.samples, self.filter_indices, self.coefficients)
            self.view = "filtered"
            self._show("Filtered signal y(n)", self.out_indices, self.out_samples)
            self.status.config(
                text=f"Done: {kind}, {window}, N={N} → {len(self.out_samples)} output samples")
            self.plot()
        else:
            self.view = "coefficients"
            self._show("Coefficients h(n)", self.filter_indices, self.coefficients)
            self.status.config(
                text=f"Coefficients computed (N={N}). Load a signal to filter it.")

    def show_coefficients(self):
        if not self.coefficients:
            messagebox.showinfo("Nothing to show", "Design a filter first.")
            return
        self.view = "coefficients"
        self._show("Coefficients h(n)", self.filter_indices, self.coefficients)

    def show_filtered(self):
        if not self.out_samples:
            messagebox.showinfo("Nothing to show",
                                "Load a signal and press Design & Filter first.")
            return
        self.view = "filtered"
        self._show("Filtered signal y(n)", self.out_indices, self.out_samples)

    def reset_output(self):
        self.filter_indices, self.coefficients = [], []
        self.out_indices, self.out_samples = [], []
        self._show("Coefficients h(n)", [], [])
        self.summary_value.config(text="—")
        self.summary_detail.config(text="Fill the specifications\nand press Design & Filter")
        self.status.config(text="Cleared")

    def plot(self):
        if not self.out_samples:
            messagebox.showinfo("Nothing to plot",
                                "Load a signal and press Design & Filter first.")
            return
        if plt is None:
            messagebox.showerror("Plotting unavailable",
                                 "Install matplotlib: pip install matplotlib")
            return
        figure, (top, bottom) = plt.subplots(2, 1, figsize=(9, 6), sharex=False)
        top.plot(self.indices, self.samples, color="#7b8497")
        top.set_title("Input signal x(n)")
        top.grid(True, alpha=0.25)
        bottom.plot(self.out_indices, self.out_samples, color="#e8613c")
        bottom.set_title(f"Filtered signal y(n) — {self.filter_type.get()}")
        bottom.set_xlabel("Discrete-time index n")
        bottom.grid(True, alpha=0.25)
        figure.tight_layout()
        plt.show()

    def _save(self, title, indices, samples, empty_message):
        if not samples:
            messagebox.showinfo("Nothing to save", empty_message)
            return
        path = filedialog.asksaveasfilename(
            title=title, defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as output:
            output.write(f"0\n0\n{len(samples)}\n")       # task header
            for n, value in zip(indices, samples):
                output.write(f"{n} {value:.10g}\n")
        self.status.config(text=f"Saved: {Path(path).name}")

    def export_coefficients(self):
        self._save("Save filter coefficients", self.filter_indices,
                   self.coefficients, "Design a filter first.")

    def export_filtered(self):
        self._save("Save filtered signal", self.out_indices,
                   self.out_samples, "Load a signal and filter it first.")


if __name__ == "__main__":
    root = tk.Tk()
    app = DSPTaskSix(root)
    root.mainloop()
