import tkinter as tk
import Solution


# =========================================================
# Window
# =========================================================

window = tk.Tk()

window.title("Digital Signal Processor")
window.geometry("750x800")

window.resizable(True, True)

window.minsize(650, 750)

# =========================================================
# Colors
# =========================================================

BG_COLOR = "#111111"
FRAME_COLOR = "#1c1c1c"
ENTRY_COLOR = "#0b0b0b"

TEXT_COLOR = "#ffffff"
SECONDARY_TEXT = "#aaaaaa"

BUTTON_COLOR = "#292929"
BUTTON_ACTIVE = "#3a3a3a"

ACCENT_COLOR = "#fe0000"


window.configure(
    bg=BG_COLOR
)


# =========================================================
# Helper Function
# =========================================================

def get_file_path(signal_name):

    if signal_name == "Signal1":

        return r"D:\DSP_Tasks\Task_1\input\Signal1.txt"

    elif signal_name == "Signal2":

        return r"D:\DSP_Tasks\Task_1\input\Signal2.txt"

    elif signal_name == "Signal3":

        return r"D:\DSP_Tasks\Task_1\input\signal3.txt"


# =========================================================
# Display Signal
# =========================================================

def display_signal():

    signal_name = selected_signal.get()

    file_path = get_file_path(signal_name)

    signal = Solution.read_signal(file_path)

    indices, samples = Solution.split_signal(signal)

    Solution.display_signal(
        indices,
        samples
    )


# =========================================================
# Add Signals
# =========================================================

def add_signals():

    first_name = first_signal.get()

    second_name = second_signal.get()

    first_file = get_file_path(first_name)

    second_file = get_file_path(second_name)

    signal1 = Solution.read_signal(first_file)

    signal2 = Solution.read_signal(second_file)

    result = Solution.add_signals(
        signal1,
        signal2
    )

    indices, samples = Solution.split_signal(result)

    Solution.display_signal(
        indices,
        samples
    )


# =========================================================
# Multiply Signal
# =========================================================

def multiply_signal():

    signal_name = multiply_signal_choice.get()

    file_path = get_file_path(signal_name)

    signal = Solution.read_signal(file_path)

    constant = float(
        constant_entry.get()
    )

    result = Solution.multiply_signal(
        signal,
        constant
    )

    indices, samples = Solution.split_signal(result)

    Solution.display_signal(
        indices,
        samples
    )


# =========================================================
# Main Title
# =========================================================

title = tk.Label(
    window,
    text="DSP SIGNAL PROCESSOR",
    font=("Consolas", 24, "bold"),
    bg=BG_COLOR,
    fg=ACCENT_COLOR
)

title.pack(
    pady=(25, 5)
)


subtitle = tk.Label(
    window,
    text="Digital Signal Processing • Task 1",
    font=("Consolas", 11),
    bg=BG_COLOR,
    fg=SECONDARY_TEXT
)

subtitle.pack(
    pady=(0, 20)
)


# =========================================================
# DISPLAY SIGNAL FRAME
# =========================================================

display_frame = tk.Frame(
    window,
    bg=FRAME_COLOR,
    highlightbackground="#333333",
    highlightthickness=1
)

display_frame.pack(
    padx=50,
    pady=10
)


display_title = tk.Label(
    display_frame,
    text="DISPLAY SIGNAL",
    font=("Consolas", 14, "bold"),
    bg=FRAME_COLOR,
    fg=TEXT_COLOR
)

display_title.grid(
    row=0,
    column=0,
    columnspan=2,
    pady=(15, 15)
)


display_label = tk.Label(
    display_frame,
    text="Select Signal:",
    font=("Consolas", 11),
    bg=FRAME_COLOR,
    fg=SECONDARY_TEXT
)

display_label.grid(
    row=1,
    column=0,
    padx=20,
    pady=10,
    sticky="e"
)


selected_signal = tk.StringVar()

selected_signal.set(
    "Signal1"
)


signal_menu = tk.OptionMenu(
    display_frame,
    selected_signal,
    "Signal1",
    "Signal2",
    "Signal3"
)

signal_menu.config(
    width=15,
    font=("Consolas", 10),
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    activebackground=BUTTON_ACTIVE,
    activeforeground=TEXT_COLOR,
    highlightthickness=0
)

signal_menu["menu"].config(
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    font=("Consolas", 10)
)

signal_menu.grid(
    row=1,
    column=1,
    padx=20,
    pady=10
)


display_button = tk.Button(
    display_frame,
    text="DISPLAY SIGNAL",
    command=display_signal,
    font=("Consolas", 10, "bold"),
    bg=BUTTON_COLOR,
    fg=ACCENT_COLOR,
    activebackground=BUTTON_ACTIVE,
    activeforeground=ACCENT_COLOR,
    relief="flat",
    width=22,
    height=2,
    cursor="hand2"
)

display_button.grid(
    row=2,
    column=0,
    columnspan=2,
    pady=(10, 20)
)


# =========================================================
# ADD SIGNALS FRAME
# =========================================================

add_frame = tk.Frame(
    window,
    bg=FRAME_COLOR,
    highlightbackground="#333333",
    highlightthickness=1
)

add_frame.pack(
    padx=50,
    pady=10
)


add_title = tk.Label(
    add_frame,
    text="ADD SIGNALS",
    font=("Consolas", 14, "bold"),
    bg=FRAME_COLOR,
    fg=TEXT_COLOR
)

add_title.grid(
    row=0,
    column=0,
    columnspan=2,
    pady=(15, 15)
)


# First Signal

first_label = tk.Label(
    add_frame,
    text="First Signal:",
    font=("Consolas", 11),
    bg=FRAME_COLOR,
    fg=SECONDARY_TEXT
)

first_label.grid(
    row=1,
    column=0,
    padx=20,
    pady=8,
    sticky="e"
)


first_signal = tk.StringVar()

first_signal.set(
    "Signal1"
)


first_menu = tk.OptionMenu(
    add_frame,
    first_signal,
    "Signal1",
    "Signal2",
    "Signal3"
)

first_menu.config(
    width=15,
    font=("Consolas", 10),
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    activebackground=BUTTON_ACTIVE,
    activeforeground=TEXT_COLOR,
    highlightthickness=0
)

first_menu["menu"].config(
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    font=("Consolas", 10)
)

first_menu.grid(
    row=1,
    column=1,
    padx=20,
    pady=8
)


# Second Signal

second_label = tk.Label(
    add_frame,
    text="Second Signal:",
    font=("Consolas", 11),
    bg=FRAME_COLOR,
    fg=SECONDARY_TEXT
)

second_label.grid(
    row=2,
    column=0,
    padx=20,
    pady=8,
    sticky="e"
)


second_signal = tk.StringVar()

second_signal.set(
    "Signal2"
)


second_menu = tk.OptionMenu(
    add_frame,
    second_signal,
    "Signal1",
    "Signal2",
    "Signal3"
)

second_menu.config(
    width=15,
    font=("Consolas", 10),
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    activebackground=BUTTON_ACTIVE,
    activeforeground=TEXT_COLOR,
    highlightthickness=0
)

second_menu["menu"].config(
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    font=("Consolas", 10)
)

second_menu.grid(
    row=2,
    column=1,
    padx=20,
    pady=8
)


# Add Button

add_button = tk.Button(
    add_frame,
    text="ADD SIGNALS",
    command=add_signals,
    font=("Consolas", 10, "bold"),
    bg=BUTTON_COLOR,
    fg=ACCENT_COLOR,
    activebackground=BUTTON_ACTIVE,
    activeforeground=ACCENT_COLOR,
    relief="flat",
    width=22,
    height=2,
    cursor="hand2"
)

add_button.grid(
    row=3,
    column=0,
    columnspan=2,
    pady=(10, 20)
)


# =========================================================
# MULTIPLY SIGNAL FRAME
# =========================================================

multiply_frame = tk.Frame(
    window,
    bg=FRAME_COLOR,
    highlightbackground="#333333",
    highlightthickness=1
)

multiply_frame.pack(
    padx=50,
    pady=10
)


multiply_title = tk.Label(
    multiply_frame,
    text="MULTIPLY SIGNAL",
    font=("Consolas", 14, "bold"),
    bg=FRAME_COLOR,
    fg=TEXT_COLOR
)

multiply_title.grid(
    row=0,
    column=0,
    columnspan=2,
    pady=(15, 15)
)


# Select Signal

multiply_label = tk.Label(
    multiply_frame,
    text="Select Signal:",
    font=("Consolas", 11),
    bg=FRAME_COLOR,
    fg=SECONDARY_TEXT
)

multiply_label.grid(
    row=1,
    column=0,
    padx=20,
    pady=8,
    sticky="e"
)


multiply_signal_choice = tk.StringVar()

multiply_signal_choice.set(
    "Signal1"
)


multiply_menu = tk.OptionMenu(
    multiply_frame,
    multiply_signal_choice,
    "Signal1",
    "Signal2",
    "Signal3"
)

multiply_menu.config(
    width=15,
    font=("Consolas", 10),
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    activebackground=BUTTON_ACTIVE,
    activeforeground=TEXT_COLOR,
    highlightthickness=0
)

multiply_menu["menu"].config(
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    font=("Consolas", 10)
)

multiply_menu.grid(
    row=1,
    column=1,
    padx=20,
    pady=8
)


# Constant

constant_label = tk.Label(
    multiply_frame,
    text="Constant:",
    font=("Consolas", 11),
    bg=FRAME_COLOR,
    fg=SECONDARY_TEXT
)

constant_label.grid(
    row=2,
    column=0,
    padx=20,
    pady=8,
    sticky="e"
)


constant_entry = tk.Entry(
    multiply_frame,
    font=("Consolas", 11),
    bg=BUTTON_COLOR,
    fg=TEXT_COLOR,
    insertbackground=TEXT_COLOR,
    justify="center",
    width=18,
    relief="flat"
)

constant_entry.insert(
    0,
    "5"
)

constant_entry.grid(
    row=2,
    column=1,
    padx=20,
    pady=8
)


# Multiply Button

multiply_button = tk.Button(
    multiply_frame,
    text="MULTIPLY SIGNAL",
    command=multiply_signal,
    font=("Consolas", 10, "bold"),
    bg=BUTTON_COLOR,
    fg=ACCENT_COLOR,
    activebackground=BUTTON_ACTIVE,
    activeforeground=ACCENT_COLOR,
    relief="flat",
    width=22,
    height=2,
    cursor="hand2"
)

multiply_button.grid(
    row=3,
    column=0,
    columnspan=2,
    pady=(10, 20)
)


# =========================================================
# Start GUI
# =========================================================

window.mainloop()