# Digital Signal Processing (DSP) Tasks

A collection of Python implementations for core Digital Signal Processing concepts. The repository contains six tasks, including signal operations, Fourier analysis, time-domain processing, correlation, and FIR filter design. All six tasks are combined in **DSP Studio** (`main.py`), a dark-themed multi-page application. The separate GUI script of each task is still available.

## Table of Contents

- [DSP Studio](#dsp-studio)
- [Project Structure](#project-structure)
- [Tasks Overview](#tasks-overview)
- [Requirements](#requirements)
- [How to Run](#how-to-run)
- [Input and Test Files](#input-and-test-files)

## DSP Studio

```bash
python main.py
```

The home page opens a separate page for each tool:

| Page | What it does |
|---|---|
| Signals | Load signal files and view continuous and discrete plots |
| Arithmetic | Add, subtract, multiply by a constant, square, normalize, accumulate |
| Quantization | Quantize by levels or bits, with encoded values and error |
| Frequency | DFT, IDFT, dominant frequencies, amplitude/phase editing, DC removal |
| Time Domain | Moving average, derivatives, shifting, folding, DC removal, convolution |
| Correlation | Cross, auto and periodic correlation, time delay analysis |
| FIR Filters | Design low-pass, high-pass, band-pass and band-stop filters and apply them |
| Self Check | Run the test routines of all six tasks |

Sample signals are loaded at start-up, and any result can be reused in another tool or saved to a file.

## Project Structure

```text
DSP_Tasks/
├── main.py
├── Task_1/
│   ├── input/
│   ├── output/
│   ├── GUI.py
│   ├── Solution.py
│   └── Task1Test.py
├── Task_2/
│   ├── Quantization/
│   ├── OUTPUT Arithmetic operations/
│   ├── GUI2.py
│   └── Task2.py
├── Task_3/
│   ├── TestCases3/
│   ├── GUI3.py
│   ├── Task3.py
│   └── TaskTests.py
├── Task_4/
│   ├── TestCases/
│   ├── GUI4.py
│   └── Task4.py
├── Task_5/
│   ├── Point1 Correlation/
│   ├── Correlation (different length)/
│   ├── GUI5.py
│   └── Task5.py
├── Task_6/
│   ├── FIR test cases/
│   ├── TestCases/
│   ├── GUI6.py
│   └── Task6.py
└── README.md
```

## Tasks Overview

### Task 1 — Basic Signal Operations

Implemented operations:
- Read signal data from text files.
- Add two signals.
- Multiply a signal by a constant.
- Split and display signal data.

Main files:
- `Task_1/Solution.py` — signal-processing functions.
- `Task_1/GUI.py` — graphical interface.
- `Task_1/Task1Test.py` — signal test utilities.

Run:
```bash
python Task_1/GUI.py
```

### Task 2 — Signal Arithmetic and Quantization

Implemented operations:
- Subtract two signals.
- Square a signal.
- Normalize signal samples to a specified range.
- Accumulate signal samples.
- Quantize a signal using a specified number of levels.

Main files:
- `Task_2/Task2.py` — processing functions.
- `Task_2/GUI2.py` — graphical interface.
- `Task_2/Quantization/` — quantization test files and input/output examples.

Run:
```bash
python Task_2/GUI2.py
```

### Task 3 — Discrete Fourier Transform (DFT)

Implemented operations:
- Calculate the DFT.
- Analyze frequency components.
- Obtain amplitude and phase information.
- Create complex frequency components from amplitude and phase.
- Modify amplitude and phase.
- Remove the DC component.
- Calculate the inverse DFT (IDFT).

Main files:
- `Task_3/Task3.py` — Fourier-processing functions.
- `Task_3/GUI3.py` — graphical interface.
- `Task_3/TaskTests.py` — test routines.

Run:
```bash
python Task_3/GUI3.py
```

### Task 4 — Time-Domain Signal Operations

Implemented operations:
- Moving average.
- First derivative.
- Second derivative.
- Signal shifting.
- Signal folding.
- Shifting a folded signal.
- DC component removal.
- Linear convolution.

Main files:
- `Task_4/Task4.py` — processing functions and test routines.
- `Task_4/GUI4.py` — graphical interface.
- `Task_4/TestCases/` — test inputs and expected outputs.

Run:
```bash
python Task_4/GUI4.py
```

### Task 5 — Correlation and Time Delay

Implemented operations:
- Normalized cross-correlation for signals of equal length.
- Normalized autocorrelation.
- Periodic cross-correlation for signals of different lengths.
- Time-delay estimation using the lag corresponding to the maximum absolute correlation value.

Main files:
- `Task_5/Task5.py` — correlation and time-delay functions.
- `Task_5/GUI5.py` — graphical interface.
- `Task_5/Point1 Correlation/` and `Task_5/Correlation (different length)/` — test inputs and expected outputs.

Run:
```bash
python Task_5/GUI5.py
```

### Task 6 — FIR Filter Design Using the Window Method

Implemented operations:
- Choose a window based on stop-band attenuation.
- Calculate the filter length.
- Generate Rectangular, Hanning, Hamming, and Blackman window values.
- Calculate the ideal impulse response.
- Design Low-Pass, High-Pass, Band-Pass, and Band-Stop FIR filters.
- Apply the designed filter using convolution.

Main files:
- `Task_6/Task6.py` — FIR design and filtering functions.
- `Task_6/GUI6.py` — graphical interface.
- `Task_6/FIR test cases/` and `Task_6/TestCases/` — filter specifications, coefficients, input signals, and expected filtered signals.

Run:
```bash
python Task_6/GUI6.py
```

## Requirements

- Python 3
- Matplotlib (used by the signal visualization interfaces)

Install Matplotlib with:

```bash
python -m pip install matplotlib
```

`tkinter` is used for the graphical interfaces and is included with many standard Python installations. If it is unavailable in your Python installation, install the appropriate Tk support for your operating system.

## How to Run

1. Download or clone the repository.
2. Open a terminal in the repository's root directory.
3. Install the required package:

   ```bash
   python -m pip install matplotlib
   ```

4. Run DSP Studio:

   ```bash
   python main.py
   ```

To open a single task instead, run its GUI script, for example `python Task_6/GUI6.py`.

Run each command from the repository root so that the task folders and their relative test-file paths can be resolved.

## Input and Test Files

The task folders include text files used as signal inputs, expected outputs, filter specifications, and test data. Keep these files in their existing folders because `main.py` and the task scripts rely on them.

---
