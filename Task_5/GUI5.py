"""DSP Task 5 — Correlation analyzer.

Run with: python GUI5.py
Optional plotting: pip install matplotlib
"""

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


def normalized_cross_correlation(signal1, signal2):
    """Same length -> N points.  Different length -> N1 + N2 - 1 points."""
    n1, n2 = len(signal1), len(signal2)
    n = n1 if n1 == n2 else n1 + n2 - 1

    x1 = list(signal1) + [0] * (n - n1)
    x2 = list(signal2) + [0] * (n - n2)

    denominator = math.sqrt(
        sum(v ** 2 for v in x1) * sum(v ** 2 for v in x2)
    ) / n
    if denominator == 0:
        raise ValueError("Cannot normalize: a signal has zero energy.")

    indices, samples = [], []
    for j in range(n):
        r = sum(x1[i] * x2[(i + j) % n] for i in range(n)) / n
        indices.append(j)
        samples.append(r / denominator)
    return indices, samples


def normalized_auto_correlation(signal):
    return normalized_cross_correlation(signal, signal)


def time_delay(signal1, signal2, sampling_period):
    """1) correlation  2) max |value|  3) save lag j  4) delay = j * Ts"""
    if sampling_period <= 0:
        raise ValueError("Sampling period Ts must be positive.")
    indices, corr = normalized_cross_correlation(signal1, signal2)
    best_j = max(indices, key=lambda j: abs(corr[j]))
    return indices, corr, best_j, best_j * sampling_period


# ---------- Application ----------

class DSPTaskFive:
    BG = "#f5f0e8"        # cream background
    CARD = "#ffffff"
    INK = "#26324a"       # navy text
    MUTED = "#7b8497"
    ACCENT = "#e8613c"    # orange
    ACCENT_HOVER = "#cf4f2b"
    LINE = "#e3dccf"
    SOFT = "#fbe9e2"

    OPERATIONS = [
        "Normalized cross-correlation",
        "Normalized auto-correlation",
        "Time delay analysis",
    ]

    def __init__(self, root):
        self.root = root
        self.root.title("Correlation Analyzer — DSP Task 5")
        self.root.geometry("1000x700")
        self.root.minsize(860, 600)
        self.root.configure(bg=self.BG)

        self.indices, self.samples = [], []
        self.second_indices, self.second_samples = [], []
        self.result_indices, self.result_samples = [], []

        self._style()
        self._build_title()
        self._build_controls()
        self._build_results()
        self._build_status()
        self._refresh_operation()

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
        btn = tk.Button(
            parent, text=text, command=command, cursor="hand2",
            bg=bg, fg=fg, activebackground=self.ACCENT_HOVER if primary else self.SOFT,
            activeforeground="white" if primary else self.INK,
            relief="flat", bd=0, padx=16, pady=8,
            highlightthickness=0 if primary else 1,
            highlightbackground=self.LINE,
            font=("Helvetica", 10, "bold" if primary else "normal"))
        return btn

    # ----- layout -----
    def _build_title(self):
        bar = tk.Frame(self.root, bg=self.BG)
        bar.pack(fill="x", padx=26, pady=(20, 12))
        tk.Label(bar, text="Correlation Analyzer", bg=self.BG, fg=self.INK,
                 font=("Helvetica", 22, "bold")).pack(side="left")
        tk.Label(bar, text="DSP · Task 5", bg=self.BG, fg=self.ACCENT,
                 font=("Helvetica", 11, "bold")).pack(side="right", pady=(10, 0))

    def _build_controls(self):
        card = self._card(self.root)
        card.pack(fill="x", padx=26)
        row = tk.Frame(card, bg=self.CARD)
        row.pack(fill="x", padx=18, pady=16)

        # signal 1
        col1 = tk.Frame(row, bg=self.CARD)
        col1.pack(side="left", padx=(0, 26))
        self._label(col1, "SIGNAL 1", fg=self.MUTED,
                    font=("Helvetica", 8, "bold")).pack(anchor="w")
        self._button(col1, "Browse…", self.load_primary).pack(anchor="w", pady=(4, 3))
        self.primary_name = self._label(col1, "No file", fg=self.MUTED)
        self.primary_name.pack(anchor="w")

        # signal 2
        col2 = tk.Frame(row, bg=self.CARD)
        col2.pack(side="left", padx=(0, 26))
        self._label(col2, "SIGNAL 2", fg=self.MUTED,
                    font=("Helvetica", 8, "bold")).pack(anchor="w")
        self._button(col2, "Browse…", self.load_secondary).pack(anchor="w", pady=(4, 3))
        self.secondary_name = self._label(col2, "No file", fg=self.MUTED)
        self.secondary_name.pack(anchor="w")

        # operation
        col3 = tk.Frame(row, bg=self.CARD)
        col3.pack(side="left", padx=(0, 26))
        self._label(col3, "OPERATION", fg=self.MUTED,
                    font=("Helvetica", 8, "bold")).pack(anchor="w")
        self.operation = tk.StringVar(value=self.OPERATIONS[0])
        box = ttk.Combobox(col3, textvariable=self.operation, state="readonly",
                           values=self.OPERATIONS, width=28)
        box.pack(anchor="w", pady=(4, 0), ipady=3)
        box.bind("<<ComboboxSelected>>", self._refresh_operation)

        # Ts
        col4 = tk.Frame(row, bg=self.CARD)
        col4.pack(side="left")
        self.parameter_label = self._label(col4, "Ts", fg=self.MUTED,
                                           font=("Helvetica", 8, "bold"))
        self.parameter_label.pack(anchor="w")
        self.parameter = tk.Entry(col4, width=10, bg=self.BG, fg=self.INK,
                                  relief="flat", font=("Consolas", 11),
                                  highlightthickness=1,
                                  highlightbackground=self.LINE,
                                  highlightcolor=self.ACCENT)
        self.parameter.pack(anchor="w", pady=(4, 0), ipady=6)

        # run
        self._button(row, "Run", self.run_operation,
                     primary=True).pack(side="right", ipadx=14)

    def _build_results(self):
        wrap = tk.Frame(self.root, bg=self.BG)
        wrap.pack(fill="both", expand=True, padx=26, pady=14)

        # left: table
        table_card = self._card(wrap)
        table_card.pack(side="left", fill="both", expand=True)
        head = tk.Frame(table_card, bg=self.CARD)
        head.pack(fill="x", padx=16, pady=(14, 8))
        self._label(head, "Result", font=("Helvetica", 12, "bold")).pack(side="left")
        self.count_label = self._label(head, "0 values", fg=self.MUTED)
        self.count_label.pack(side="right")

        frame = tk.Frame(table_card, bg=self.CARD)
        frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.table = ttk.Treeview(frame, columns=("n", "value"), show="headings")
        self.table.heading("n", text="Lag  j")
        self.table.heading("value", text="Normalized correlation")
        self.table.column("n", width=100, anchor="center")
        self.table.column("value", width=240, anchor="center")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # right: summary + actions
        side = tk.Frame(wrap, bg=self.BG, width=270)
        side.pack(side="left", fill="y", padx=(14, 0))
        side.pack_propagate(False)

        info = self._card(side)
        info.pack(fill="x")
        self._label(info, "TIME DELAY", fg=self.MUTED,
                    font=("Helvetica", 8, "bold")).pack(anchor="w", padx=16, pady=(14, 2))
        self.delay_value = self._label(info, "—", fg=self.ACCENT,
                                       font=("Helvetica", 26, "bold"))
        self.delay_value.pack(anchor="w", padx=16)
        self.delay_detail = self._label(info, "Run “Time delay analysis”",
                                        fg=self.MUTED, wraplength=230, justify="left")
        self.delay_detail.pack(anchor="w", padx=16, pady=(2, 14))


        self._button(side, "Plot", self.plot).pack(fill="x")
        self._button(side, "Export TXT", self.export).pack(fill="x", pady=8)
        self._button(side, "Clear", self.reset_output).pack(fill="x")

    def _build_status(self):
        self.status = tk.Label(self.root, text="Load signal 1 to begin",
                               bg=self.BG, fg=self.MUTED, anchor="w",
                               font=("Helvetica", 9))
        self.status.pack(fill="x", padx=26, pady=(0, 12))

    # ----- behaviour -----
    def _refresh_operation(self, _event=None):
        needs_ts = self.operation.get() == "Time delay analysis"
        self.parameter_label.config(text="Ts" if needs_ts else "Ts (not needed)")
        self.parameter.config(state="normal")
        self.parameter.delete(0, "end")
        if needs_ts:
            self.parameter.insert(0, "1")
        else:
            self.parameter.config(state="disabled")

    def _load(self, title):
        path = filedialog.askopenfilename(
            title=title, filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return None
        return (path, *read_signal(path))

    def load_primary(self):
        try:
            loaded = self._load("Select signal 1")
            if loaded is None:
                return
            path, self.indices, self.samples = loaded
            self.primary_name.config(
                text=f"{Path(path).name} · {len(self.samples)} samples", fg=self.INK)
            self.status.config(text=f"Signal 1 loaded: {Path(path).name}")
        except Exception as error:
            messagebox.showerror("Could not load signal", str(error))

    def load_secondary(self):
        try:
            loaded = self._load("Select signal 2")
            if loaded is None:
                return
            path, self.second_indices, self.second_samples = loaded
            self.secondary_name.config(
                text=f"{Path(path).name} · {len(self.second_samples)} samples",
                fg=self.INK)
            self.status.config(text=f"Signal 2 loaded: {Path(path).name}")
        except Exception as error:
            messagebox.showerror("Could not load signal", str(error))

    def _show(self, indices, samples):
        self.table.delete(*self.table.get_children())
        for n, value in zip(indices, samples):
            self.table.insert("", "end", values=(n, f"{value:.8g}"))
        self.count_label.config(text=f"{len(samples)} values")

    def _clear_delay(self):
        self.delay_value.config(text="—")
        self.delay_detail.config(text="Run “Time delay analysis”")

    def run_operation(self):
        if not self.samples:
            messagebox.showwarning("Input required", "Choose signal 1 first.")
            return
        op = self.operation.get()
        self._clear_delay()
        try:
            if op == "Normalized auto-correlation":
                ni, y = normalized_auto_correlation(self.samples)
            else:
                if not self.second_samples:
                    raise ValueError("Choose signal 2 first.")
                if op == "Normalized cross-correlation":
                    ni, y = normalized_cross_correlation(
                        self.samples, self.second_samples)
                else:
                    try:
                        ts = float(self.parameter.get())
                    except ValueError:
                        raise ValueError("Ts must be a number.")
                    ni, y, j, delay = time_delay(
                        self.samples, self.second_samples, ts)
                    self.delay_value.config(text=f"{delay:.6g}")
                    self.delay_detail.config(
                        text=f"lag j = {j},  Ts = {ts:g}\ndelay = {j} × {ts:g}")
            self.result_indices, self.result_samples = ni, y
            self._show(ni, y)
            self.status.config(text=f"Done: {op} ({len(y)} values)")
        except (ValueError, ZeroDivisionError) as error:
            messagebox.showerror("Check your input", str(error))

    def reset_output(self):
        self.result_indices, self.result_samples = [], []
        self._show([], [])
        self._clear_delay()
        self.status.config(text="Cleared")

    def plot(self):
        if not self.result_samples:
            messagebox.showinfo("Nothing to plot", "Run an operation first.")
            return
        if plt is None:
            messagebox.showerror("Plotting unavailable",
                                 "Install matplotlib: pip install matplotlib")
            return
        figure, axis = plt.subplots(figsize=(8, 4.5))
        axis.stem(self.result_indices, self.result_samples)
        axis.set_title(self.operation.get())
        axis.set_xlabel("Lag j")
        axis.set_ylabel("Normalized correlation")
        axis.grid(True, alpha=0.25)
        figure.tight_layout()
        plt.show()

    def export(self):
        if not self.result_samples:
            messagebox.showinfo("Nothing to export", "Run an operation first.")
            return
        path = filedialog.asksaveasfilename(
            title="Export output sequence", defaultextension=".txt",
            filetypes=[("Text files", "*.txt")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as output:
            output.write(f"0\n1\n{len(self.result_samples)}\n")   # task header
            for n, value in zip(self.result_indices, self.result_samples):
                output.write(f"{n} {value:.12g}\n")
        self.status.config(text=f"Exported: {Path(path).name}")


if __name__ == "__main__":
    root = tk.Tk()
    app = DSPTaskFive(root)
    root.mainloop()
