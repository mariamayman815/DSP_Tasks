"""DSP Task 4 — standalone, redesigned Time Domain workbench.

Run with: python Task4_GUI.py
Optional plotting: pip install matplotlib
"""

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
            if len(parts) < 2:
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


def moving_average(indices, samples, window):
    if not 1 <= window <= len(samples):
        raise ValueError(f"Window size must be between 1 and {len(samples)}.")
    return indices[:len(samples) - window + 1], [
        sum(samples[i:i + window]) / window
        for i in range(len(samples) - window + 1)
    ]


def differentiate(indices, samples, order):
    if order == 1:
        return indices[1:], [
            samples[i] - samples[i - 1] for i in range(1, len(samples))
        ]
    if order == 2:
        return indices[1:-1], [
            samples[i + 1] - 2 * samples[i] + samples[i - 1]
            for i in range(1, len(samples) - 1)
        ]
    raise ValueError("Derivative order must be 1 or 2.")


def shift(indices, samples, amount):
    return [n + amount for n in indices], samples.copy()


def fold(indices, samples):
    pairs = sorted((-n, value) for n, value in zip(indices, samples))
    return [n for n, _ in pairs], [value for _, value in pairs]


def remove_dc(samples):
    if not samples:
        return []
    average = sum(samples) / len(samples)
    return [value - average for value in samples]


def convolution(indices_a, samples_a, indices_b, samples_b):
    result = {}
    for n_a, x_a in zip(indices_a, samples_a):
        for n_b, x_b in zip(indices_b, samples_b):
            n = n_a + n_b
            result[n] = result.get(n, 0.0) + x_a * x_b
    output_indices = sorted(result)
    return output_indices, [result[n] for n in output_indices]


# ---------- Application ----------

class DSPTaskFour:
    BG = "#101827"
    PANEL = "#182438"
    PANEL_ALT = "#202f45"
    TEXT = "#edf3fb"
    MUTED = "#a9bad0"
    ACCENT = "#66e0c2"
    ACCENT_DARK = "#183e43"

    def __init__(self, root):
        self.root = root
        self.root.title("SIGNAL LAB  /  DSP • TASK 04")
        self.root.geometry("1100x740")
        self.root.minsize(900, 620)
        self.root.configure(bg=self.BG)

        self.indices, self.samples = [], []
        self.second_indices, self.second_samples = [], []
        self.result_indices, self.result_samples = [], []
        self.source_name = "No signal loaded"
        self.second_name = "No second signal"

        self._style()
        self._build_header()
        self._build_workspace()
        self._build_footer()
        self._refresh_operation()

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", padding=6)
        style.configure(
            "Treeview", background=self.PANEL, fieldbackground=self.PANEL,
            foreground=self.TEXT, rowheight=29, borderwidth=0,
            font=("Consolas", 10)
        )
        style.configure(
            "Treeview.Heading", background=self.PANEL_ALT,
            foreground=self.ACCENT, font=("Segoe UI", 10, "bold"),
            padding=8, relief="flat"
        )
        style.map("Treeview", background=[("selected", self.ACCENT_DARK)])
        style.configure("Vertical.TScrollbar", background=self.PANEL_ALT)

    def _label(self, parent, text, **kwargs):
        return tk.Label(
            parent, text=text, bg=kwargs.pop("bg", self.PANEL),
            fg=kwargs.pop("fg", self.TEXT), font=kwargs.pop("font", ("Segoe UI", 10)),
            **kwargs
        )

    def _button(self, parent, text, command, primary=False):
        return tk.Button(
            parent, text=text, command=command, cursor="hand2",
            bg=self.ACCENT if primary else self.PANEL_ALT,
            fg=self.BG if primary else self.TEXT,
            activebackground="#8cf1dc" if primary else "#30445e",
            activeforeground=self.BG if primary else self.TEXT,
            relief="flat", bd=0, padx=14, pady=9,
            font=("Segoe UI", 10, "bold" if primary else "normal")
        )

    def _build_header(self):
        header = tk.Frame(self.root, bg=self.BG)
        header.pack(fill="x", padx=28, pady=(22, 16))
        tk.Label(
            header, text="SIGNAL LAB", bg=self.BG, fg=self.ACCENT,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")
        tk.Label(
            header, text="Time-domain workbench", bg=self.BG, fg=self.TEXT,
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", pady=(3, 0))
        tk.Label(
            header, text="DSP TASK 04     /     PROCESS • INSPECT • EXPORT",
            bg=self.BG, fg=self.MUTED, font=("Consolas", 9)
        ).pack(anchor="w", pady=(5, 0))

    def _build_workspace(self):
        body = tk.Frame(self.root, bg=self.BG)
        body.pack(fill="both", expand=True, padx=28, pady=(0, 14))

        self.sidebar = tk.Frame(body, bg=self.PANEL, width=305)
        self.sidebar.pack(side="left", fill="y", padx=(0, 16))
        self.sidebar.pack_propagate(False)
        self._label(self.sidebar, "01  /  INPUT SIGNAL", fg=self.ACCENT,
                    font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(19, 9))
        self._button(self.sidebar, "Choose signal file  ↗", self.load_primary,
                     primary=True).pack(fill="x", padx=16)
        self.primary_name = self._label(
            self.sidebar, self.source_name, fg=self.MUTED, wraplength=260,
            justify="left"
        )
        self.primary_name.pack(anchor="w", padx=18, pady=(8, 14))

        self._button(self.sidebar, "Choose second signal", self.load_secondary
                     ).pack(fill="x", padx=16)
        self.secondary_name = self._label(
            self.sidebar, self.second_name, fg=self.MUTED, wraplength=260,
            justify="left"
        )
        self.secondary_name.pack(anchor="w", padx=18, pady=(8, 18))

        tk.Frame(self.sidebar, bg="#34445a", height=1).pack(fill="x", padx=16)
        self._label(self.sidebar, "02  /  PROCESSING", fg=self.ACCENT,
                    font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(17, 10))
        self._label(self.sidebar, "Operation").pack(anchor="w", padx=18)
        self.operation = tk.StringVar(value="Moving average")
        self.operation_box = ttk.Combobox(
            self.sidebar, textvariable=self.operation, state="readonly",
            values=[
                "Moving average", "First derivative", "Second derivative",
                "Delay / advance", "Fold signal", "Shift folded signal",
                "Remove DC component", "Convolution"
            ]
        )
        self.operation_box.pack(fill="x", padx=16, pady=(5, 13))
        self.operation_box.bind("<<ComboboxSelected>>", self._refresh_operation)

        self.parameter_label = self._label(self.sidebar, "Window length")
        self.parameter_label.pack(anchor="w", padx=18)
        self.parameter = tk.Entry(
            self.sidebar, bg="#0e1725", fg=self.TEXT, insertbackground=self.TEXT,
            relief="flat", font=("Consolas", 11)
        )
        self.parameter.insert(0, "3")
        self.parameter.pack(fill="x", padx=16, pady=(5, 14), ipady=8)
        self.run_button = self._button(self.sidebar, "Run operation   →",
                                       self.run_operation, primary=True)
        self.run_button.pack(fill="x", padx=16, pady=(4, 8))
        self._button(self.sidebar, "Reset output", self.reset_output).pack(fill="x", padx=16)

        self.content = tk.Frame(body, bg=self.PANEL)
        self.content.pack(side="left", fill="both", expand=True)
        top = tk.Frame(self.content, bg=self.PANEL)
        top.pack(fill="x", padx=18, pady=(18, 10))
        self._label(top, "OUTPUT SEQUENCE", fg=self.ACCENT,
                    font=("Segoe UI", 10, "bold")).pack(side="left")
        self.count_label = self._label(top, "0 samples", fg=self.MUTED,
                                       font=("Consolas", 9))
        self.count_label.pack(side="right")

        table_frame = tk.Frame(self.content, bg=self.PANEL)
        table_frame.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        self.table = ttk.Treeview(table_frame, columns=("n", "value"), show="headings")
        self.table.heading("n", text="INDEX  n")
        self.table.heading("value", text="AMPLITUDE")
        self.table.column("n", width=130, anchor="center")
        self.table.column("value", width=220, anchor="center")
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        buttons = tk.Frame(self.content, bg=self.PANEL)
        buttons.pack(fill="x", padx=16, pady=(0, 16))
        self._button(buttons, "Plot sequence", self.plot).pack(side="left")
        self._button(buttons, "Export TXT", self.export).pack(side="left", padx=8)

    def _build_footer(self):
        footer = tk.Frame(self.root, bg=self.BG)
        footer.pack(fill="x", padx=28, pady=(0, 13))
        self.status = tk.Label(
            footer, text="READY  •  Load a signal to begin",
            bg=self.BG, fg=self.MUTED, anchor="w", font=("Consolas", 9)
        )
        self.status.pack(fill="x")

    def _refresh_operation(self, _event=None):
        op = self.operation.get()
        labels = {
            "Moving average": ("Window length", "3"),
            "Delay / advance": ("Shift k  (+ delay, − advance)", "2"),
            "Shift folded signal": ("Shift k  (+ delay, − advance)", "2"),
        }
        label, default = labels.get(op, ("No parameter required", ""))
        self.parameter_label.config(text=label)
        self.parameter.config(state="normal" if op in labels else "disabled")
        self.parameter.delete(0, "end")
        self.parameter.insert(0, default)
        self.run_button.config(text="Run convolution   →" if op == "Convolution"
                               else "Run operation   →")

    def load_primary(self):
        path = filedialog.askopenfilename(
            title="Select input signal", filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            self.indices, self.samples = read_signal(path)
            self.source_name = Path(path).name
            self.primary_name.config(text=f"{self.source_name}\n{len(self.samples)} samples")
            self.status.config(text=f"LOADED  •  {self.source_name}")
            self._show(self.indices, self.samples)
        except Exception as error:
            messagebox.showerror("Could not load signal", str(error))

    def load_secondary(self):
        path = filedialog.askopenfilename(
            title="Select second input signal", filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            self.second_indices, self.second_samples = read_signal(path)
            self.second_name = Path(path).name
            self.secondary_name.config(text=f"{self.second_name}\n{len(self.second_samples)} samples")
            self.status.config(text=f"SECOND SIGNAL LOADED  •  {self.second_name}")
        except Exception as error:
            messagebox.showerror("Could not load second signal", str(error))

    def _show(self, indices, samples):
        self.table.delete(*self.table.get_children())
        for n, value in zip(indices, samples):
            self.table.insert("", "end", values=(n, f"{value:.8g}"))
        self.count_label.config(text=f"{len(samples)} samples")

    def run_operation(self):
        if not self.samples:
            messagebox.showwarning("Input required", "Choose an input signal first.")
            return
        op = self.operation.get()
        try:
            if op == "Moving average":
                ni, y = moving_average(self.indices, self.samples, int(self.parameter.get()))
            elif op == "First derivative":
                ni, y = differentiate(self.indices, self.samples, 1)
            elif op == "Second derivative":
                ni, y = differentiate(self.indices, self.samples, 2)
            elif op == "Delay / advance":
                ni, y = shift(self.indices, self.samples, int(self.parameter.get()))
            elif op == "Fold signal":
                ni, y = fold(self.indices, self.samples)
            elif op == "Shift folded signal":
                fi, fy = fold(self.indices, self.samples)
                ni, y = shift(fi, fy, int(self.parameter.get()))
            elif op == "Remove DC component":
                ni, y = self.indices.copy(), remove_dc(self.samples)
            elif op == "Convolution":
                if not self.second_samples:
                    raise ValueError("Choose the second signal before convolution.")
                ni, y = convolution(
                    self.indices, self.samples, self.second_indices, self.second_samples
                )
            else:
                raise ValueError("Select an operation.")
            self.result_indices, self.result_samples = ni, y
            self._show(ni, y)
            self.status.config(text=f"DONE  •  {op.upper()}  •  {len(y)} output samples")
        except (ValueError, ZeroDivisionError) as error:
            messagebox.showerror("Check your input", str(error))

    def reset_output(self):
        self.result_indices, self.result_samples = [], []
        self._show([], [])
        self.status.config(text="OUTPUT CLEARED")

    def plot(self):
        if not self.result_samples:
            messagebox.showinfo("Nothing to plot", "Run an operation first.")
            return
        if plt is None:
            messagebox.showerror("Plotting unavailable", "Install matplotlib: pip install matplotlib")
            return
        figure, axis = plt.subplots(figsize=(8, 4.5))
        markerline, stemlines, baseline = axis.stem(self.result_indices, self.result_samples)
        axis.set_title(self.operation.get())
        axis.set_xlabel("Discrete-time index n")
        axis.set_ylabel("Amplitude")
        axis.grid(True, alpha=0.25)
        figure.tight_layout()
        plt.show()

    def export(self):
        if not self.result_samples:
            messagebox.showinfo("Nothing to export", "Run an operation first.")
            return
        path = filedialog.asksaveasfilename(
            title="Export output sequence", defaultextension=".txt",
            filetypes=[("Text files", "*.txt")]
        )
        if not path:
            return
        with open(path, "w", encoding="utf-8") as output:
            output.write("Index Sample\n")
            for n, value in zip(self.result_indices, self.result_samples):
                output.write(f"{n} {value:.12g}\n")
        self.status.config(text=f"EXPORTED  •  {Path(path).name}")


if __name__ == "__main__":
    root = tk.Tk()
    app = DSPTaskFour(root)
    root.mainloop()
