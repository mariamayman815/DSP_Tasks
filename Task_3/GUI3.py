"""DSP Task 3 GUI: Frequency-domain operations and official test-case checks."""
from __future__ import annotations

import contextlib
import io
import math
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import Task3

BASE_DIR = Path(__file__).resolve().parent
TEST_DIR = BASE_DIR / "TestCases3"
DFT_INPUT = TEST_DIR / "Test Cases" / "DFT" / "input_Signal_DFT.txt"
IDFT_INPUT = TEST_DIR / "Test Cases" / "IDFT" / "Input_Signal_IDFT_A,Phase.txt"
DC_INPUT = TEST_DIR / "Remove DC component" / "DC_component_input.txt"


class FrequencyDomainGUI:
    # Dark, low-glare palette; keep groups and controls visually distinct.
    BG = "#101722"
    SIDEBAR = "#151F2D"
    PANEL = "#1B2737"
    PANEL_ALT = "#202F42"
    FIELD = "#111B28"
    BORDER = "#304158"
    TEXT = "#E8EEF7"
    MUTED = "#9AAAC0"
    CYAN = "#56C8F0"
    TEAL = "#54D6B4"
    ORANGE = "#FFB86B"
    RED = "#FF758F"

    def __init__(self, root):
        self.root = root
        self.root.title("DSP Task 3 | Frequency Domain")
        self.root.geometry("1360x900")
        self.root.minsize(1120, 740)
        self.root.configure(bg=self.BG)

        self.samples: list[float] = []
        self.indices: list[int] = []
        self.components: list[complex] = []
        self.frequencies: list[float] = []
        self.norm_amplitudes: list[float] = []
        self.phases: list[float] = []
        self.dominant: list[dict] = []
        self.reconstructed: list[float] = []
        self.sampling_frequency: float = 8.0
        self.source_mode = "samples"

        self._configure_styles()
        self._build_menu()
        self._build_ui()
        self._set_status("Ready. Enter samples or load an official example, then calculate the DFT.")

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", background="#E0E7FF", foreground="#312E81",
                        font=("Segoe UI", 9, "bold"), padding=(10, 7), borderwidth=0)
        style.map("TButton", background=[("active", "#C7D2FE")] )
        style.configure("Accent.TButton", background="#4F46E5", foreground="#FFFFFF",
                        font=("Segoe UI", 9, "bold"), padding=(10, 8))
        style.map("Accent.TButton", background=[("active", "#4338CA")] )
        style.configure("Green.TButton", background="#0F766E", foreground="#FFFFFF",
                        font=("Segoe UI", 9, "bold"), padding=(10, 8))
        style.map("Green.TButton", background=[("active", "#115E59")] )
        style.configure("Treeview", background="#FFFFFF", fieldbackground="#FFFFFF",
                        foreground="#273449", rowheight=27, borderwidth=0,
                        font=("Consolas", 9))
        style.configure("Treeview.Heading", background="#E0E7FF", foreground="#312E81",
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#C7D2FE")] ,
                  foreground=[("selected", "#1E1B4B")] )
        style.configure("Vertical.TScrollbar", background="#C7D2FE",
                        troughcolor="#EEF2FF", arrowcolor="#4338CA")

    def _build_menu(self):
        # A compact application menu replaces the old full-width dropdown bar.
        menu = tk.Menu(self.root, tearoff=False, bg="#FFFBEB", fg="#292524",
                       activebackground="#FDE68A", activeforeground="#292524")
        for label, command in [
            ("Calculate DFT", self.run_dft),
            ("Dominant frequencies", self.show_dominant),
            ("Edit amplitude / phase", self._focus_editor),
            ("Remove DC component", self.remove_dc),
            ("Reconstruct with IDFT", self.run_idft),
            ("Run official tests", self.run_official_tests),
        ]:
            menu.add_command(label=label, command=command)
        self.root.config(menu=menu)

    def _build_ui(self):
        # Fresh cool-blue / indigo theme (distinct from the previous beige and dark versions).
        self.BG = "#EEF2FF"
        self.SIDEBAR = "#F8FAFF"
        self.PANEL = "#FFFFFF"
        self.PANEL_ALT = "#E0E7FF"
        self.FIELD = "#F8FAFC"
        self.BORDER = "#C7D2FE"
        self.TEXT = "#172554"
        self.MUTED = "#64748B"
        self.CYAN = "#4F46E5"
        self.TEAL = "#0F766E"
        self.ORANGE = "#D97706"
        self.RED = "#DC2626"

        self.root.title("Waveform Studio | Frequency Domain")
        self.root.geometry("1390x860")
        self.root.minsize(1050, 700)
        self.root.configure(bg=self.BG)

        # New layout: slim title strip, command ribbon, then editor + visual workspace.
        top = tk.Frame(self.root, bg="#312E81", height=76)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="WAVEFORM STUDIO", bg="#312E81", fg="#A5B4FC",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=22, pady=(12, 0))
        tk.Label(top, text="Frequency domain  ·  DSP Task 03", bg="#312E81", fg="#FFFFFF",
                 font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=22)

        ribbon = tk.Frame(self.root, bg="#E0E7FF", height=48)
        ribbon.pack(fill="x")
        ribbon.pack_propagate(False)
        tk.Label(ribbon, text="ANALYSIS TOOLS", bg="#E0E7FF", fg="#3730A3",
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=(20, 12))
        ttk.Button(ribbon, text="Analyze signal", style="Accent.TButton",
                   command=self.run_dft).pack(side="left", padx=4, pady=6)
        ttk.Button(ribbon, text="Dominant bins", command=self.show_dominant).pack(side="left", padx=4, pady=6)
        ttk.Button(ribbon, text="Remove DC", command=self.remove_dc).pack(side="left", padx=4, pady=6)
        ttk.Button(ribbon, text="Reconstruct", style="Green.TButton",
                   command=self.run_idft).pack(side="left", padx=4, pady=6)
        ttk.Button(ribbon, text="Test cases", command=self.run_official_tests).pack(side="right", padx=16, pady=6)

        body = tk.Frame(self.root, bg=self.BG)
        body.pack(fill="both", expand=True, padx=16, pady=14)
        body.columnconfigure(0, minsize=300, weight=0)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=self.BG, width=300)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        left.grid_propagate(False)
        right = tk.Frame(body, bg=self.BG)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)

        input_card = self._card(left, "SIGNAL INPUT")
        tk.Label(input_card, text="Enter sample values", bg=self.PANEL, fg=self.MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(0, 5))
        self.signal_text = tk.Text(input_card, height=5, wrap="word", bg=self.FIELD, fg=self.TEXT,
                                   insertbackground=self.CYAN, relief="solid", bd=1, padx=9, pady=8,
                                   font=("Consolas", 10), highlightthickness=0)
        self.signal_text.pack(fill="x", padx=12)
        self.signal_text.insert("1.0", "1 3 5 7 9 11 13 15")
        tk.Label(input_card, text="Sampling frequency Fs (Hz)", bg=self.PANEL, fg=self.TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=14, pady=(11, 4))
        self.fs_var = tk.StringVar(value="8")
        tk.Entry(input_card, textvariable=self.fs_var, bg=self.FIELD, fg=self.TEXT,
                 insertbackground=self.CYAN, relief="solid", bd=1, font=("Consolas", 10)).pack(
                     fill="x", padx=12, ipady=5)
        tk.Label(input_card, text="QUICK LOAD", bg=self.PANEL, fg=self.CYAN,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=14, pady=(12, 5))
        quick = tk.Frame(input_card, bg=self.PANEL)
        quick.pack(fill="x", padx=9, pady=(0, 12))
        for label, kind in [("DFT sample", "dft"), ("DC example", "dc"), ("IDFT data", "idft")]:
            ttk.Button(quick, text=label, command=lambda k=kind: self.load_example(k)).pack(
                side="left", expand=True, fill="x", padx=3)

        edit_card = self._card(left, "COMPONENT EDITOR")
        tk.Label(edit_card, text="Select a row in the table, or enter its bin number.",
                 bg=self.PANEL, fg=self.MUTED, wraplength=260, justify="left",
                 font=("Segoe UI", 9)).pack(anchor="w", padx=13, pady=(0, 8))
        editor = tk.Frame(edit_card, bg=self.PANEL)
        editor.pack(fill="x", padx=12)
        editor.columnconfigure(1, weight=1)
        for row, label, attr, value in [
            (0, "Bin index", "bin_var", "0"),
            (1, "Magnitude", "amp_var", ""),
            (2, "Phase (rad)", "phase_var", ""),
        ]:
            tk.Label(editor, text=label, bg=self.PANEL, fg=self.TEXT).grid(
                row=row, column=0, sticky="w", pady=5)
            var = tk.StringVar(value=value)
            setattr(self, attr, var)
            if attr == "bin_var":
                self.bin_entry = tk.Entry(editor, textvariable=var, bg=self.FIELD, fg=self.TEXT,
                                          insertbackground=self.CYAN, relief="solid", bd=1)
                widget = self.bin_entry
            else:
                widget = tk.Entry(editor, textvariable=var, bg=self.FIELD, fg=self.TEXT,
                                  insertbackground=self.CYAN, relief="solid", bd=1)
            widget.grid(row=row, column=1, sticky="ew", padx=(10, 0), pady=4, ipady=4)
        ttk.Button(edit_card, text="Apply magnitude", command=self.modify_amplitude).pack(
            fill="x", padx=12, pady=(10, 4))
        ttk.Button(edit_card, text="Apply phase", command=self.modify_phase).pack(
            fill="x", padx=12, pady=(0, 12))

        self.summary_var = tk.StringVar(value="Enter a signal and choose Analyze signal to begin.")
        summary = tk.Frame(right, bg="#E0F2FE", highlightbackground="#7DD3FC", highlightthickness=1)
        summary.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        tk.Label(summary, textvariable=self.summary_var, bg="#E0F2FE", fg="#075985",
                 justify="left", font=("Segoe UI", 10, "bold"), padx=14, pady=10,
                 wraplength=850).pack(fill="x")

        workspace = tk.Frame(right, bg=self.PANEL, highlightbackground=self.BORDER, highlightthickness=1)
        workspace.grid(row=1, column=0, sticky="nsew")
        workspace.columnconfigure(0, weight=1)
        workspace.rowconfigure(0, weight=3)
        workspace.rowconfigure(1, weight=2)
        chart_area = tk.Frame(workspace, bg=self.PANEL)
        chart_area.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        chart_area.columnconfigure(0, weight=1)
        chart_area.rowconfigure(0, weight=1)
        self.figure = Figure(figsize=(8.5, 4.1), dpi=100, facecolor=self.PANEL)
        self.ax_amp = self.figure.add_subplot(211)
        self.ax_phase = self.figure.add_subplot(212, sharex=self.ax_amp)
        self.canvas = FigureCanvasTkAgg(self.figure, master=chart_area)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")
        self._draw_empty_plots()

        table_frame = tk.Frame(workspace, bg=self.PANEL)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        table_frame.rowconfigure(1, weight=1)
        table_frame.columnconfigure(0, weight=1)
        tk.Label(table_frame, text="FREQUENCY COMPONENTS", bg=self.PANEL, fg=self.CYAN,
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", pady=(2, 7))
        columns = ("k", "frequency", "magnitude", "normalized", "phase")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", height=7, selectmode="browse")
        labels = {"k": "Bin", "frequency": "Frequency (Hz)", "magnitude": "Magnitude |F[k]|",
                  "normalized": "Normalized amplitude", "phase": "Phase (rad)"}
        widths = {"k": 55, "frequency": 120, "magnitude": 140, "normalized": 155, "phase": 120}
        for col in columns:
            self.table.heading(col, text=labels[col])
            self.table.column(col, width=widths[col], anchor="center", stretch=True)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.grid(row=1, column=0, sticky="nsew")
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.table.bind("<<TreeviewSelect>>", self._on_table_select)

        self.status_var = tk.StringVar()
        tk.Label(self.root, textvariable=self.status_var, bg="#312E81", fg="#E7E5E4",
                 anchor="w", padx=16, pady=8, font=("Segoe UI", 9)).pack(fill="x", side="bottom")

    def _card(self, parent, title):
        card = tk.Frame(parent, bg="#FFFFFF", highlightbackground="#C7D2FE", highlightthickness=1)
        card.pack(fill="x", pady=(0, 12))
        tk.Label(card, text=title, bg="#FFFFFF", fg="#4F46E5",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=13, pady=(12, 9))
        return card

    def _draw_empty_plots(self):
        for ax, title, ylabel in (
            (self.ax_amp, "Normalized amplitude", "Amplitude (0–1)"),
            (self.ax_phase, "Phase spectrum", "Phase (rad)"),
        ):
            ax.clear()
            ax.set_facecolor(self.FIELD)
            ax.set_title(title, color=self.TEXT, fontsize=10, loc="left", pad=10, fontweight="bold")
            ax.set_ylabel(ylabel, color=self.MUTED, fontsize=8)
            ax.set_xlabel("Frequency (Hz)", color=self.MUTED, fontsize=8)
            ax.tick_params(colors=self.MUTED, labelsize=8)
            ax.grid(True, color=self.BORDER, alpha=0.8, linestyle="--", linewidth=0.6)
            for spine in ax.spines.values():
                spine.set_color(self.BORDER)
            ax.text(0.5, 0.48, "Run DFT to display spectrum", transform=ax.transAxes,
                    ha="center", va="center", color=self.MUTED, fontsize=9)
        self.figure.tight_layout(pad=2.0)
        self.canvas.draw_idle()

    def _set_status(self, text):
        self.status_var.set(text)

    @staticmethod
    def _read_amp_phase(path):
        amplitudes, phases = [], []
        with open(path, "r", encoding="utf-8") as file:
            # The supplied files have a three-line header.
            file.readline(); file.readline(); file.readline()
            for line in file:
                parts = line.split()
                if len(parts) >= 2:
                    try:
                        amplitudes.append(float(parts[0].rstrip("fF")))
                        phases.append(float(parts[1].rstrip("fF")))
                    except ValueError:
                        continue
        if not amplitudes:
            raise ValueError(f"No amplitude/phase values found in {path.name}.")
        return amplitudes, phases

    def load_example(self, kind):
        try:
            if kind == "dft":
                if not DFT_INPUT.exists():
                    raise FileNotFoundError(f"Missing official test input:\n{DFT_INPUT}")
                _, values = Task3.ReadSignalFile(str(DFT_INPUT))
                if not values:
                    raise ValueError("The DFT example contains no samples.")
                self.signal_text.delete("1.0", "end")
                self.signal_text.insert("1.0", " ".join(f"{v:g}" for v in values))
                self.fs_var.set("8")
                self.source_mode = "samples"
                self._set_status(f"Loaded official DFT input: {len(values)} samples.")
            elif kind == "dc":
                if not DC_INPUT.exists():
                    raise FileNotFoundError(f"Missing official DC input:\n{DC_INPUT}")
                _, values = Task3.ReadSignalFile(str(DC_INPUT))
                if not values:
                    raise ValueError("The DC example contains no samples.")
                self.signal_text.delete("1.0", "end")
                self.signal_text.insert("1.0", " ".join(f"{v:g}" for v in values))
                self.fs_var.set(str(len(values)))
                self.source_mode = "samples"
                self._set_status(f"Loaded official DC-removal input: {len(values)} samples.")
            elif kind == "idft":
                if not IDFT_INPUT.exists():
                    raise FileNotFoundError(f"Missing official IDFT input:\n{IDFT_INPUT}")
                amplitudes, phases = self._read_amp_phase(IDFT_INPUT)
                self.components = [Task3.CreateComplexComponent(a, p) for a, p in zip(amplitudes, phases)]
                self.samples = []
                self.source_mode = "components"
                self.sampling_frequency = float(self.fs_var.get() or len(self.components))
                self._refresh_spectrum()
                self._set_status(f"Loaded official IDFT input: {len(self.components)} frequency components. Choose Reconstruct signal.")
            else:
                raise ValueError("Unknown example type.")
        except Exception as exc:
            messagebox.showerror("Could not load example", str(exc))

    def _parse_samples(self):
        raw = self.signal_text.get("1.0", "end").strip()
        if not raw:
            raise ValueError("Enter at least one sample value.")
        values = [float(token) for token in raw.replace(",", " ").replace(";", " ").split()]
        if not values or not all(math.isfinite(v) for v in values):
            raise ValueError("Samples must be finite real numbers.")
        return values

    def _validate_fs(self):
        fs = float(self.fs_var.get().strip())
        if not math.isfinite(fs) or fs <= 0:
            raise ValueError("Sampling frequency Fs must be a positive number.")
        return fs

    def run_dft(self):
        try:
            self.samples = self._parse_samples()
            self.indices = list(range(len(self.samples)))
            self.sampling_frequency = self._validate_fs()
            self.components = Task3.DFT(self.samples)
            self.source_mode = "samples"
            self.reconstructed = []
            self._refresh_spectrum()
            self._set_status(f"DFT complete · N = {len(self.samples)} · Fs = {self.sampling_frequency:g} Hz.")
        except Exception as exc:
            messagebox.showerror("Cannot calculate DFT", str(exc))

    def _refresh_spectrum(self):
        if not self.components:
            self._draw_empty_plots()
            return
        if not math.isfinite(self.sampling_frequency) or self.sampling_frequency <= 0:
            self.sampling_frequency = float(len(self.components) or 1)
        self.frequencies, self.norm_amplitudes, self.phases, self.dominant = Task3.AnalyzeDFT(
            self.components, self.sampling_frequency)
        self.ax_amp.clear(); self.ax_phase.clear()
        self._format_axis(self.ax_amp, "Normalized amplitude", "Amplitude (0–1)")
        self._format_axis(self.ax_phase, "Phase spectrum", "Phase (rad)")
        order = sorted(range(len(self.frequencies)), key=lambda i: self.frequencies[i])
        freq = [self.frequencies[i] for i in order]
        amps = [self.norm_amplitudes[i] for i in order]
        phases = [self.phases[i] for i in order]
        self.ax_amp.plot(freq, amps, color=self.CYAN, linewidth=1.7, marker="o", markersize=3.5)
        self.ax_amp.fill_between(freq, amps, 0, color=self.CYAN, alpha=0.12)
        self.ax_amp.set_ylim(-0.03, 1.08)
        self.ax_phase.plot(freq, phases, color=self.TEAL, linewidth=1.6, marker="o", markersize=3.5)
        self.figure.tight_layout(pad=2.0)
        self.canvas.draw_idle()
        self._refresh_table()
        strong = ", ".join(f"{item['frequency']:.3g} Hz" for item in self.dominant) or "none"
        self.summary_var.set(f"N = {len(self.components)}  |  Fs = {self.sampling_frequency:g} Hz\nStrong bins: {strong}")

    def _format_axis(self, ax, title, ylabel):
        ax.set_facecolor(self.FIELD)
        ax.set_title(title, color=self.TEXT, fontsize=10, loc="left", pad=10, fontweight="bold")
        ax.set_ylabel(ylabel, color=self.MUTED, fontsize=8)
        ax.set_xlabel("Frequency (Hz)", color=self.MUTED, fontsize=8)
        ax.tick_params(colors=self.MUTED, labelsize=8)
        ax.grid(True, color=self.BORDER, alpha=0.8, linestyle="--", linewidth=0.6)
        for spine in ax.spines.values():
            spine.set_color(self.BORDER)

    def _refresh_table(self):
        for row in self.table.get_children():
            self.table.delete(row)
        for k, (freq, comp, norm_amp, phase) in enumerate(zip(
                self.frequencies, self.components, self.norm_amplitudes, self.phases)):
            self.table.insert("", "end", iid=str(k), values=(
                k, f"{freq:.6g}", f"{abs(comp):.6g}", f"{norm_amp:.4f}", f"{phase:.6g}"))
        self._sync_editor(0)

    def _sync_editor(self, k):
        if self.components and 0 <= k < len(self.components):
            self.bin_var.set(str(k))
            self.amp_var.set(f"{abs(self.components[k]):.8g}")
            self.phase_var.set(f"{math.atan2(self.components[k].imag, self.components[k].real):.8g}")

    def _on_table_select(self, _event=None):
        selected = self.table.selection()
        if selected:
            self._sync_editor(int(selected[0]))

    def _selected_index(self):
        if not self.components:
            raise ValueError("Calculate DFT or load the official IDFT input first.")
        k = int(self.bin_var.get().strip())
        if not 0 <= k < len(self.components):
            raise ValueError(f"Bin index must be between 0 and {len(self.components)-1}.")
        return k

    def _focus_editor(self):
        self.bin_entry.focus_set()
        self._set_status("Select a table row or enter a bin index, then edit its magnitude or phase.")

    def modify_amplitude(self):
        try:
            k = self._selected_index()
            value = float(self.amp_var.get().strip())
            if not math.isfinite(value) or value < 0:
                raise ValueError("Magnitude must be a finite, non-negative number.")
            Task3.ModifyAmplitudeAndPhase(self.components, k, "amplitude", value)
            self._refresh_spectrum()
            self.table.selection_set(str(k))
            self._set_status(f"Magnitude updated for bin {k}; conjugate partner updated where applicable.")
        except Exception as exc:
            messagebox.showerror("Cannot modify magnitude", str(exc))

    def modify_phase(self):
        try:
            k = self._selected_index()
            value = float(self.phase_var.get().strip())
            if not math.isfinite(value):
                raise ValueError("Phase must be a finite number of radians.")
            Task3.ModifyAmplitudeAndPhase(self.components, k, "phase", value)
            self._refresh_spectrum()
            self.table.selection_set(str(k))
            self._set_status(f"Phase updated for bin {k}; conjugate partner updated where applicable.")
        except Exception as exc:
            messagebox.showerror("Cannot modify phase", str(exc))

    def show_dominant(self):
        if not self.components:
            messagebox.showwarning("Run DFT first", "Calculate DFT or load the official IDFT example first.")
            return
        if not self.dominant:
            messagebox.showinfo("Dominant frequencies", "No bins meet the task threshold: normalized amplitude > 0.5.")
            return
        lines = [f"Bin {x['index']}: {x['frequency']:.6g} Hz | normalized amplitude {x['amplitude']:.4f} | phase {x['phase']:.6g} rad"
                 for x in self.dominant]
        messagebox.showinfo("Dominant frequencies (normalized amplitude > 0.5)", "\n".join(lines))

    def remove_dc(self):
        if not self.components:
            messagebox.showwarning("Run DFT first", "Calculate DFT or load an IDFT example first.")
            return
        Task3.RemoveDC(self.components)
        self._refresh_spectrum()
        if self.table.exists("0"):
            self.table.selection_set("0")
        self._set_status("DC component F[0] set to zero. Use Reconstruct signal (IDFT) to see the effect.")

    def run_idft(self):
        if not self.components:
            messagebox.showwarning("Load frequency data first", "Calculate DFT or load the official IDFT input first.")
            return
        self.reconstructed = Task3.IDFT(self.components)
        self._show_reconstruction()
        self._set_status(f"IDFT complete · reconstructed {len(self.reconstructed)} samples.")

    def _show_reconstruction(self):
        win = tk.Toplevel(self.root)
        win.title("DSP Task 3 | IDFT Reconstruction")
        win.geometry("900x570")
        win.minsize(720, 460)
        win.configure(bg=self.BG)
        tk.Label(win, text="Reconstructed signal", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=20, pady=(17, 3))
        tk.Label(win, text="IDFT output · tiny imaginary round-off is discarded for real-valued signals.",
                 bg=self.BG, fg=self.MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=20)
        fig = Figure(figsize=(8.5, 3.8), dpi=100, facecolor=self.PANEL)
        ax = fig.add_subplot(111)
        ax.set_facecolor(self.FIELD)
        n = list(range(len(self.reconstructed)))
        ax.plot(n, self.reconstructed, color=self.ORANGE, marker="o", markersize=3.5, linewidth=1.6)
        ax.set_xlabel("Sample index n", color=self.MUTED)
        ax.set_ylabel("Amplitude", color=self.MUTED)
        ax.set_title("IDFT output", color=self.TEXT, loc="left")
        ax.tick_params(colors=self.MUTED)
        ax.grid(True, color=self.BORDER, alpha=0.8, linestyle="--", linewidth=0.6)
        for spine in ax.spines.values(): spine.set_color(self.BORDER)
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=18, pady=12)
        output = tk.Text(win, height=4, bg=self.FIELD, fg=self.TEXT, relief="flat",
                         font=("Consolas", 9), wrap="word", padx=10, pady=8)
        output.pack(fill="x", padx=18, pady=(0, 15))
        output.insert("1.0", "Reconstructed samples:\n" + "  ".join(f"{v:.6g}" for v in self.reconstructed))
        output.configure(state="disabled")

    def run_official_tests(self):
        """Run the supplied TaskTests.py against the official comparison files."""
        try:
            import importlib.util
            test_file = BASE_DIR / "TaskTests.py"
            if not test_file.exists():
                raise FileNotFoundError(f"TaskTests.py was not found here:\n{test_file}")
            spec = importlib.util.spec_from_file_location("task3_official_tests", test_file)
            if spec is None or spec.loader is None:
                raise ImportError("Could not load TaskTests.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            captured = io.StringIO()
            with contextlib.redirect_stdout(captured):
                results = [module.test_dft(), module.test_idft(), module.test_remove_dc()]
            output = captured.getvalue().strip()
            summary = f"\n\nFINAL RESULT: {sum(bool(x) for x in results)}/{len(results)} test groups passed."
            self._show_test_results(output + summary, all(results))
            self._set_status(f"Official test comparison finished · {sum(bool(x) for x in results)}/{len(results)} groups passed.")
        except Exception as exc:
            messagebox.showerror("Official tests could not run", f"{exc}\n\nCheck that TaskTests.py and TestCases3 are inside the Task_3 folder.")

    def _show_test_results(self, text, success):
        win = tk.Toplevel(self.root)
        win.title("Official Task 3 test results")
        win.geometry("700x470")
        win.configure(bg=self.BG)
        color = self.TEAL if success else self.ORANGE
        tk.Label(win, text="Official comparison results", bg=self.BG, fg=color,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=18, pady=(17, 10))
        box = tk.Text(win, bg=self.FIELD, fg=self.TEXT, insertbackground=self.CYAN,
                      font=("Consolas", 10), relief="flat", wrap="word", padx=13, pady=12)
        box.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        box.insert("1.0", text)
        box.configure(state="disabled")


def main():
    root = tk.Tk()
    FrequencyDomainGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
