"""Modern GUI for Task 6 FIR filter design. Keep this file beside Task6.py."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import traceback

import Task6 as fir

try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
    import numpy as np
except Exception as exc:  # Matplotlib is needed only for plotting
    Figure = None
    PLOT_IMPORT_ERROR = exc


BG = "#0b1020"
PANEL = "#121a2d"
PANEL_2 = "#18233b"
TEXT = "#edf2ff"
MUTED = "#93a4c4"
ACCENT = "#70e1cf"
ACCENT_2 = "#8ca7ff"
ORANGE = "#ffbd69"


class FIRStudio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("FIR Studio | DSP Task 6")
        self.geometry("1220x820")
        self.minsize(1050, 700)
        self.configure(bg=BG)
        self.signal_path = None
        self.signal_indices = None
        self.signal_samples = None
        self.result = None
        self.output_indices = None
        self.output_samples = None
        self._style()
        self._build()

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=PANEL_2, background=PANEL_2,
                        foreground=TEXT, arrowcolor=ACCENT, padding=7)
        style.configure("TEntry", fieldbackground=PANEL_2, foreground=TEXT,
                        insertcolor=TEXT, padding=8)
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                        foreground=TEXT, rowheight=27, borderwidth=0)
        style.configure("Treeview.Heading", background=PANEL_2, foreground=ACCENT,
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#263b5c")])

    def _label(self, parent, value, color=MUTED, size=9, bold=False):
        return tk.Label(parent, text=value, bg=parent.cget("bg"), fg=color,
                        font=("Segoe UI", size, "bold" if bold else "normal"))

    def _entry(self, parent, variable, width=14):
        return ttk.Entry(parent, textvariable=variable, width=width)

    def _button(self, parent, text, command, primary=False):
        return tk.Button(parent, text=text, command=command,
                         bg=ACCENT if primary else PANEL_2,
                         fg=BG if primary else TEXT,
                         activebackground=ACCENT_2, activeforeground=BG,
                         relief="flat", bd=0, padx=16, pady=10,
                         cursor="hand2", font=("Segoe UI", 9, "bold"))

    def _build(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=26, pady=(22, 14))
        tk.Label(header, text="FIR / STUDIO", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(header, text="Shape the signal.", bg=BG, fg=TEXT,
                 font=("Segoe UI", 25, "bold")).pack(anchor="w", pady=(3, 0))
        tk.Label(header, text="Window-based filter design  ·  convolution  ·  signal inspection",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=26, pady=(0, 22))
        left = tk.Frame(body, bg=PANEL, width=320, highlightthickness=1,
                        highlightbackground="#26334d")
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(16, 0))

        self._build_controls(left)
        self._build_results(right)

    def _build_controls(self, parent):
        tk.Label(parent, text="FILTER DESIGN", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(18, 12))
        self.kind = tk.StringVar(value="Low pass")
        self.fs = tk.StringVar(value="8000")
        self.atten = tk.StringVar(value="50")
        self.transition = tk.StringVar(value="500")
        self.fc = tk.StringVar(value="1500")
        self.f1 = tk.StringVar(value="1000")
        self.f2 = tk.StringVar(value="3000")

        form = tk.Frame(parent, bg=PANEL)
        form.pack(fill="x", padx=18)
        self._label(form, "FILTER TYPE", size=8, bold=True).pack(anchor="w")
        combo = ttk.Combobox(form, textvariable=self.kind, state="readonly",
                             values=["Low pass", "High pass", "Band pass", "Band stop"])
        combo.pack(fill="x", pady=(5, 13))
        combo.bind("<<ComboboxSelected>>", self._toggle_cutoffs)

        self._field(form, "Sampling frequency · Fs (Hz)", self.fs)
        self._field(form, "Stopband attenuation · As (dB)", self.atten)
        self._field(form, "Transition band (Hz)", self.transition)

        self.fc_frame = tk.Frame(form, bg=PANEL)
        self._field(self.fc_frame, "Cutoff frequency · Fc (Hz)", self.fc)
        self.band_frame = tk.Frame(form, bg=PANEL)
        self._field(self.band_frame, "Lower edge · F1 (Hz)", self.f1)
        self._field(self.band_frame, "Upper edge · F2 (Hz)", self.f2)
        self.fc_frame.pack(fill="x")

        tk.Frame(parent, bg="#26334d", height=1).pack(fill="x", padx=18, pady=16)
        tk.Label(parent, text="INPUT SIGNAL", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18)
        self.file_label = tk.Label(parent, text="No signal selected", bg=PANEL,
                                   fg=MUTED, wraplength=270, justify="left",
                                   font=("Segoe UI", 9))
        self.file_label.pack(anchor="w", padx=18, pady=(8, 9))
        self._button(parent, "＋  Choose signal file", self._choose_signal).pack(fill="x", padx=18)

        self._button(parent, "DESIGN FILTER  →", self._run, primary=True).pack(fill="x", padx=18, pady=(18, 8))
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", padx=18)
        self._button(row, "Save coefficients", self._save_coefficients).pack(side="left", expand=True, fill="x")
        self._button(row, "Run tests", self._run_tests).pack(side="left", expand=True, fill="x", padx=(7, 0))
        tk.Label(parent, text="Tip: choose a signal file to view its filtered output.",
                 bg=PANEL, fg=MUTED, wraplength=270, justify="left",
                 font=("Segoe UI", 8)).pack(anchor="w", padx=18, pady=(16, 0))

    def _field(self, parent, title, variable):
        self._label(parent, title, size=8, bold=True).pack(anchor="w")
        self._entry(parent, variable).pack(fill="x", pady=(5, 11))

    def _toggle_cutoffs(self, _event=None):
        if self.kind.get() in ("Low pass", "High pass"):
            self.band_frame.pack_forget()
            self.fc_frame.pack(fill="x")
        else:
            self.fc_frame.pack_forget()
            self.band_frame.pack(fill="x")

    def _build_results(self, parent):
        stats = tk.Frame(parent, bg=BG)
        stats.pack(fill="x")
        self.stat_vars = {}
        for key, label in [("window", "WINDOW"), ("length", "TAPS"),
                           ("order", "FILTER ORDER"), ("status", "STATUS")]:
            card = tk.Frame(stats, bg=PANEL, padx=14, pady=11,
                            highlightthickness=1, highlightbackground="#26334d")
            card.pack(side="left", fill="x", expand=True, padx=(0, 9))
            tk.Label(card, text=label, bg=PANEL, fg=MUTED,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            var = tk.StringVar(value="—")
            self.stat_vars[key] = var
            tk.Label(card, textvariable=var, bg=PANEL, fg=TEXT,
                     font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(4, 0))

        plot_panel = tk.Frame(parent, bg=PANEL, highlightthickness=1,
                              highlightbackground="#26334d")
        plot_panel.pack(fill="both", expand=True, pady=(14, 12))
        titlebar = tk.Frame(plot_panel, bg=PANEL)
        titlebar.pack(fill="x", padx=16, pady=(12, 4))
        tk.Label(titlebar, text="SIGNAL VIEW", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        self.plot_hint = tk.Label(titlebar, text="Waiting for a design", bg=PANEL,
                                  fg=MUTED, font=("Segoe UI", 8))
        self.plot_hint.pack(side="right")
        self.plot_host = tk.Frame(plot_panel, bg=PANEL)
        self.plot_host.pack(fill="both", expand=True, padx=8, pady=8)
        self._placeholder()

        bottom = tk.Frame(parent, bg=PANEL, highlightthickness=1,
                          highlightbackground="#26334d")
        bottom.pack(fill="x")
        tk.Label(bottom, text="FILTER COEFFICIENTS", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(11, 6))
        columns = ("index", "value")
        self.table = ttk.Treeview(bottom, columns=columns, show="headings", height=4)
        self.table.heading("index", text="n")
        self.table.heading("value", text="h[n]")
        self.table.column("index", width=80, anchor="center")
        self.table.column("value", width=220, anchor="center")
        self.table.pack(fill="x", padx=15, pady=(0, 12))
        self.status = tk.StringVar(value="Ready · configure a filter to begin")
        tk.Label(parent, textvariable=self.status, bg=BG, fg=MUTED,
                 font=("Segoe UI", 8), anchor="w").pack(fill="x", pady=(8, 0))

    def _placeholder(self):
        for child in self.plot_host.winfo_children():
            child.destroy()
        tk.Label(self.plot_host, text="Your signal plots will appear here",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 13)).pack(expand=True)

    def _choose_signal(self):
        path = filedialog.askopenfilename(title="Choose input signal",
            filetypes=[("Signal text files", "*.txt *.dat *.csv"), ("All files", "*.*")])
        if not path:
            return
        try:
            indices, samples = fir.ReadSignalFile(path)
            self.signal_path = Path(path)
            self.signal_indices, self.signal_samples = indices, samples
            self.file_label.configure(text=f"{self.signal_path.name}\n{len(samples)} samples", fg=TEXT)
            self.status.set("Signal loaded · ready to filter")
        except Exception as exc:
            messagebox.showerror("Could not load signal", str(exc))

    def _run(self):
        try:
            kind = self.kind.get()
            args = dict(filter_type=kind, fs=float(self.fs.get()),
                        stopband_attenuation=float(self.atten.get()),
                        transition_band=float(self.transition.get()))
            if kind in ("Low pass", "High pass"):
                args["fc"] = float(self.fc.get())
            else:
                args["f1"], args["f2"] = float(self.f1.get()), float(self.f2.get())
            self.result = fir.DesignFIRFilter(**args)
            if self.signal_samples is not None:
                self.output_indices, self.output_samples = fir.Convolution(
                    self.signal_indices, self.signal_samples,
                    self.result["indices"], self.result["coefficients"])
            else:
                self.output_indices = self.output_samples = None
            self._refresh_stats()
            self._refresh_table()
            self._draw_plots()
            self.status.set("Filter designed successfully" if self.signal_samples is None
                            else "Filter designed · signal convolved successfully")
        except Exception as exc:
            messagebox.showerror("Design error", str(exc))
            self.status.set("Design failed · check the specifications")

    def _refresh_stats(self):
        self.stat_vars["window"].set(self.result["window"])
        self.stat_vars["length"].set(str(self.result["N"]))
        self.stat_vars["order"].set(str(self.result["order"]))
        self.stat_vars["status"].set("READY")
        self.plot_hint.configure(text=f"{self.result['filter_type'].title()}  /  {self.result['N']} taps")

    def _refresh_table(self):
        self.table.delete(*self.table.get_children())
        pairs = list(zip(self.result["indices"], self.result["coefficients"]))
        if len(pairs) > 13:
            shown = pairs[:6] + [("…", "…")] + pairs[-6:]
        else:
            shown = pairs
        for index, value in shown:
            self.table.insert("", "end", values=(index, f"{value:.10f}" if isinstance(value, float) else value))

    def _draw_plots(self):
        if Figure is None:
            self._placeholder()
            tk.Label(self.plot_host, text=f"Install matplotlib to enable plots: {PLOT_IMPORT_ERROR}",
                     bg=PANEL, fg=ORANGE).pack()
            return
        for child in self.plot_host.winfo_children():
            child.destroy()
        fig = Figure(figsize=(8, 4.3), dpi=100, facecolor=PANEL)
        axes = fig.subplots(2, 1)
        coeff = self.result["coefficients"]
        idx = self.result["indices"]
        axes[0].stem(idx, coeff, linefmt="#70e1cf", markerfmt="o", basefmt="#50617d")
        axes[0].set_title("FIR impulse response · h[n]", color=TEXT, fontsize=10, loc="left")
        axes[0].set_xlabel("Sample index", color=MUTED)
        axes[0].grid(True, alpha=.18)
        self._dark_axis(axes[0])
        if self.output_samples is not None:
            axes[1].plot(self.output_indices, self.output_samples, color="#8ca7ff", linewidth=1.2)
            axes[1].set_title("Filtered output · y[n]", color=TEXT, fontsize=10, loc="left")
            axes[1].set_xlabel("Sample index", color=MUTED)
        elif self.signal_samples is not None:
            axes[1].plot(self.signal_indices, self.signal_samples, color="#ffbd69", linewidth=1.0)
            axes[1].set_title("Input signal · x[n]", color=TEXT, fontsize=10, loc="left")
            axes[1].set_xlabel("Sample index", color=MUTED)
        else:
            axes[1].text(.5, .5, "Load an input signal to see the filtered output",
                         ha="center", va="center", color=MUTED, transform=axes[1].transAxes)
            axes[1].set_title("OUTPUT", color=TEXT, fontsize=10, loc="left")
        axes[1].grid(True, alpha=.18)
        self._dark_axis(axes[1])
        fig.tight_layout(pad=2.0)
        canvas = FigureCanvasTkAgg(fig, master=self.plot_host)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        toolbar_frame = tk.Frame(self.plot_host, bg=PANEL)
        toolbar_frame.pack(fill="x")
        toolbar = NavigationToolbar2Tk(canvas, toolbar_frame, pack_toolbar=False)
        toolbar.update()
        toolbar.pack(side="left")

    @staticmethod
    def _dark_axis(ax):
        ax.set_facecolor(PANEL)
        ax.tick_params(colors=MUTED, labelsize=8)
        for spine in ax.spines.values():
            spine.set_color("#34425e")
        ax.xaxis.label.set_color(MUTED)
        ax.yaxis.label.set_color(MUTED)

    def _save_coefficients(self):
        if not self.result:
            messagebox.showinfo("Nothing to save", "Design a filter first.")
            return
        path = filedialog.asksaveasfilename(title="Save FIR coefficients",
            defaultextension=".txt", initialfile="FIR_coefficients.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if path:
            try:
                fir.SaveCoefficients(path, self.result["indices"], self.result["coefficients"])
                self.status.set(f"Coefficients saved · {Path(path).name}")
                messagebox.showinfo("Saved", "Filter coefficients saved successfully.")
            except Exception as exc:
                messagebox.showerror("Save error", str(exc))

    def _run_tests(self):
        try:
            ok = fir.RunTests()
            messagebox.showinfo("Official test cases", "All test cases passed." if ok
                                else "Some tests failed. Check the console output.")
        except Exception as exc:
            messagebox.showerror("Test error", f"Could not run tests:\n{exc}\n\nMake sure the TestCases folder and CompareSignal.py are beside Task6.py.")


if __name__ == "__main__":
    app = FIRStudio()
    app.mainloop()
