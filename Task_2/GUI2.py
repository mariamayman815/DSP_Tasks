
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from Task2 import ReadSignalFile, Subtraction, Squaring, Normalization, Accumulation, Quantization

# Midnight blue + cyan palette (no white plotting area)
BG = "#0B1220"
PANEL = "#111C2E"
PANEL_2 = "#1B2A41"
TEXT = "#E8F0FA"
MUTED = "#91A4BD"
ACCENT = "#38BDF8"
TEAL = "#2DD4BF"
GRID = "#2B405B"

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
SIGNAL_FILES = {
    "Signal 1": PROJECT / "Task_1" / "input" / "Signal1.txt",
    "Signal 2": PROJECT / "Task_1" / "input" / "Signal2.txt",
}
QUANT_FILE = HERE / "Quantization" / "Quan1_input.txt"

class DSPDarkGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DSP Signal Lab | Task 2")
        self.geometry("1120x760")
        self.minsize(920, 650)
        self.configure(bg=BG)

        self.mode = tk.StringVar(value="Arithmetic")
        self.operation = tk.StringVar(value="Subtraction (Signal 2 − Signal 1)")
        self.signal1 = tk.StringVar(value="Signal 1")
        self.signal2 = tk.StringVar(value="Signal 2")
        self.levels = tk.StringVar(value="8")
        self.status = tk.StringVar(value="Ready — choose an operation and press Run")

        self._style()
        self._build()
        self._update_controls()

    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TCombobox", fieldbackground=PANEL_2, background=PANEL_2,
                    foreground=TEXT, arrowcolor=TEXT, bordercolor=GRID, padding=7)
        s.map("TCombobox", fieldbackground=[("readonly", PANEL_2)],
              foreground=[("readonly", TEXT)], selectbackground=[("readonly", PANEL_2)],
              selectforeground=[("readonly", TEXT)])
        s.configure("Dark.Horizontal.TProgressbar", troughcolor=PANEL, background=ACCENT)

    def _label(self, parent, text, **kwargs):
        return tk.Label(parent, text=text, bg=kwargs.get("bg", PANEL), fg=kwargs.get("fg", TEXT),
                        font=kwargs.get("font", ("Segoe UI", 10)), anchor=kwargs.get("anchor", "w"))

    def _button(self, parent, text, command, primary=False):
        color = ACCENT if primary else PANEL_2
        fg = "#07111F" if primary else TEXT
        return tk.Button(parent, text=text, command=command, bg=color, fg=fg,
                         activebackground=TEAL if primary else GRID, activeforeground=BG,
                         relief="flat", bd=0, padx=17, pady=10,
                         font=("Segoe UI", 10, "bold"), cursor="hand2")

    def _build(self):
        header = tk.Frame(self, bg=BG, padx=24, pady=18)
        header.pack(fill="x")
        tk.Label(header, text="◈  DSP SIGNAL LAB", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(header, text="Task 2  ·  Arithmetic operations & quantization", bg=BG,
                 fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))

        controls = tk.Frame(self, bg=BG, padx=20)
        controls.pack(fill="x", pady=(0, 14))
        controls.grid_columnconfigure(0, weight=1)
        controls.grid_columnconfigure(1, weight=2)

        # Keep the clearer, grouped feel of the first GUI, but with automatic inputs.
        input_box = tk.Frame(controls, bg=PANEL, padx=15, pady=13,
                             highlightthickness=1, highlightbackground=GRID)
        input_box.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(input_box, text="INPUT SIGNALS", bg=PANEL, fg=TEAL,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 9))
        mode_row = tk.Frame(input_box, bg=PANEL)
        mode_row.pack(fill="x", pady=(0, 9))
        self._label(mode_row, "Mode", fg=MUTED).pack(side="left", padx=(0, 12))
        self.mode_box = ttk.Combobox(mode_row, textvariable=self.mode, values=["Arithmetic", "Quantization"], state="readonly", width=15)
        self.mode_box.pack(side="left", fill="x", expand=True)
        self.mode_box.bind("<<ComboboxSelected>>", lambda _e: self._update_controls())
        signal_row = tk.Frame(input_box, bg=PANEL)
        signal_row.pack(fill="x", pady=3)
        self._label(signal_row, "Signal 1", fg=MUTED, width=9).pack(side="left")
        self.signal1_box = ttk.Combobox(signal_row, textvariable=self.signal1, state="readonly", values=list(SIGNAL_FILES))
        self.signal1_box.pack(side="left", fill="x", expand=True)
        signal2_row = tk.Frame(input_box, bg=PANEL)
        signal2_row.pack(fill="x", pady=3)
        self._label(signal2_row, "Signal 2", fg=MUTED, width=9).pack(side="left")
        self.signal2_box = ttk.Combobox(signal2_row, textvariable=self.signal2, state="readonly", values=list(SIGNAL_FILES))
        self.signal2_box.pack(side="left", fill="x", expand=True)
        tk.Label(input_box, text="Files load automatically from the task folders.", bg=PANEL,
                 fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(8, 0))

        operation_box = tk.Frame(controls, bg=PANEL, padx=15, pady=13,
                                 highlightthickness=1, highlightbackground=GRID)
        operation_box.grid(row=0, column=1, sticky="nsew")
        tk.Label(operation_box, text="OPERATION", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 9))
        self.operation_box = ttk.Combobox(operation_box, textvariable=self.operation, state="readonly", values=[
            "Subtraction (Signal 2 − Signal 1)", "Squaring (Signal 1)",
            "Normalize Signal 1 (−1 to 1)", "Normalize Signal 2 (0 to 1)",
            "Accumulation (Signal 1)", "Quantization",
        ])
        self.operation_box.pack(fill="x")
        action_row = tk.Frame(operation_box, bg=PANEL)
        action_row.pack(fill="x", pady=(12, 0))
        self.level_label = self._label(action_row, "Levels", fg=MUTED)
        self.level_box = ttk.Combobox(action_row, textvariable=self.levels, values=["2", "4", "8", "16", "32", "64"], state="readonly", width=7)
        self.level_label.pack(side="left")
        self.level_box.pack(side="left", padx=(9, 16))
        self._button(action_row, "Run Operation  →", self._run, primary=True).pack(side="right")

        results = tk.Frame(self, bg=BG, padx=20)
        results.pack(fill="both", expand=True)
        top = tk.Frame(results, bg=BG)
        top.pack(fill="x", pady=(0, 8))
        tk.Label(top, text="RESULTS", bg=BG, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(side="left")
        tk.Label(top, text="PLOTS + OUTPUT", bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="right")

        body = tk.Frame(results, bg=BG)
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        self.plot_panel = tk.Frame(body, bg=PANEL, padx=8, pady=8)
        self.plot_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.figure = Figure(figsize=(7.2, 4.4), dpi=100, facecolor=PANEL)
        self.axes = self.figure.add_subplot(111)
        self._plot_style(self.axes, "Signal plot will appear here")
        self.axes.text(0.5, 0.5, "Run an operation to visualize the result",
                       transform=self.axes.transAxes, ha="center", va="center",
                       color=MUTED, fontsize=11, alpha=0.9)
        self.figure.tight_layout(pad=2.2)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.plot_panel)
        self.canvas.get_tk_widget().configure(bg=PANEL, highlightthickness=0, bd=0)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.output_panel = tk.Frame(body, bg=PANEL, padx=12, pady=12)
        self.output_panel.grid(row=0, column=1, sticky="nsew")
        tk.Label(self.output_panel, text="OUTPUT DETAILS", bg=PANEL, fg=TEAL,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 9))
        self.output = tk.Text(self.output_panel, bg="#0C1524", fg=TEXT, insertbackground=TEXT,
                              selectbackground=ACCENT, relief="flat", bd=0, wrap="word",
                              font=("Consolas", 9), padx=10, pady=10)
        self.output.pack(fill="both", expand=True)
        self.output.insert("1.0", "Your results will appear here.\n\nChoose a workspace and press Run.")
        self.output.configure(state="disabled")

        footer = tk.Label(self, textvariable=self.status, bg="#0D1118", fg=MUTED,
                          font=("Segoe UI", 9), anchor="w", padx=20, pady=8)
        footer.pack(fill="x", side="bottom", pady=(12, 0))

    def _update_controls(self):
        quant = self.mode.get() == "Quantization"
        if quant:
            self.operation.set("Quantization")
            self.operation_box.configure(state="disabled")
            self.signal2_box.configure(state="disabled")
            self.signal1_box.configure(state="disabled")
            self.level_label.pack(side="left")
            self.level_box.pack(side="left", padx=(9, 16))
        else:
            self.operation_box.configure(state="readonly")
            self.signal2_box.configure(state="readonly")
            self.signal1_box.configure(state="readonly")
            self.level_label.pack_forget()
            self.level_box.pack_forget()
            if self.operation.get() == "Quantization":
                self.operation.set("Subtraction (Signal 2 − Signal 1)")

    @staticmethod
    def _read(path):
        if not path.exists():
            raise FileNotFoundError(f"Couldn't find this input file:\n{path}\n\nCheck that GUI2_Dark.py is beside Task2.py and the task folders are in the expected locations.")
        indices, samples = ReadSignalFile(str(path))
        if not samples:
            raise ValueError(f"No samples were read from:\n{path}")
        return indices, samples

    def _set_output(self, text):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def _plot_style(self, ax, title):
        ax.set_facecolor("#111C2E")
        ax.set_title(title, color=TEXT, fontsize=10, pad=12)
        ax.set_xlabel("Sample index", color=MUTED)
        ax.set_ylabel("Amplitude", color=MUTED)
        ax.tick_params(colors=MUTED, labelsize=8)
        for spine in ax.spines.values():
            spine.set_color(GRID)
        ax.grid(True, color=GRID, alpha=0.65, linewidth=0.7)

    def _run(self):
        try:
            self.axes.clear()
            if self.mode.get() == "Quantization":
                indices, samples = self._read(QUANT_FILE)
                levels = int(self.levels.get())
                if max(samples) == min(samples):
                    raise ValueError("Quantization needs samples with different values.")
                interval_indices, encoded, quantized, errors = Quantization(samples, levels)
                self._plot_style(self.axes, "Original vs quantized signal")
                self.axes.plot(indices, samples, color=ACCENT, marker="o", markersize=3, linewidth=1.4, label="Original")
                self.axes.step(indices, quantized, where="mid", color=TEAL, marker="s", markersize=3, linewidth=1.4, label="Quantized")
                self.axes.legend(facecolor=PANEL_2, labelcolor=TEXT, edgecolor=GRID, fontsize=8)
                bits = len(encoded[0]) if encoded else 0
                details = ["QUANTIZATION", f"Input: {QUANT_FILE.name}", f"Levels: {levels}", f"Bits: {bits}",
                           f"Samples: {len(samples)}", "", "Encoded values:", str(encoded), "", "Quantized values:",
                           str([round(v, 5) for v in quantized]), "", "Errors:", str([round(v, 5) for v in errors])]
                self._set_output("\n".join(details))
                self.status.set("Quantization completed successfully.")
            else:
                p1, p2 = SIGNAL_FILES[self.signal1.get()], SIGNAL_FILES[self.signal2.get()]
                indices1, samples1 = self._read(p1)
                indices2, samples2 = self._read(p2)
                op = self.operation.get()
                if op.startswith("Subtraction"):
                    if len(samples1) != len(samples2):
                        raise ValueError("Both signals must contain the same number of samples for subtraction.")
                    result = Subtraction(samples2, samples1)
                    result_indices, title = indices1, "Signal 2 − Signal 1"
                elif op.startswith("Squaring"):
                    result = Squaring(samples1); result_indices, title = indices1, "Squared Signal 1"
                elif op.startswith("Normalize Signal 1"):
                    result = Normalization(samples1, -1, 1); result_indices, title = indices1, "Signal 1 normalized to [−1, 1]"
                elif op.startswith("Normalize Signal 2"):
                    result = Normalization(samples2, 0, 1); result_indices, title = indices2, "Signal 2 normalized to [0, 1]"
                else:
                    result = Accumulation(samples1); result_indices, title = indices1, "Accumulation of Signal 1"
                self._plot_style(self.axes, title)
                self.axes.plot(result_indices, result, color=TEAL, marker=".", markersize=4, linewidth=1.5, label="Result")
                self.axes.legend(facecolor=PANEL_2, labelcolor=TEXT, edgecolor=GRID, fontsize=8)
                count = min(35, len(result))
                details = [title.upper(), f"Signal 1: {self.signal1.get()}  ({len(samples1)} samples)",
                           f"Signal 2: {self.signal2.get()}  ({len(samples2)} samples)", f"Result samples: {len(result)}", "",
                           "First result values:"]
                details.extend(f"{result_indices[i]}  →  {result[i]:.6f}" for i in range(count))
                if len(result) > count:
                    details.append(f"… plus {len(result) - count} more values")
                self._set_output("\n".join(details))
                self.status.set(f"{title} completed successfully.")
            self.figure.tight_layout(pad=2.2)
            self.canvas.draw()
        except Exception as exc:
            self.status.set("Something went wrong — check the message.")
            messagebox.showerror("Couldn't run operation", str(exc))

if __name__ == "__main__":
    DSPDarkGUI().mainloop()
