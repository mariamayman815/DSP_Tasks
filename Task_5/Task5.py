from pathlib import Path
import math
import sys

# ============================================================
# PATHS
# ============================================================
BASE_DIR = Path(__file__).resolve().parent
POINT1_DIR = BASE_DIR / "Point1 Correlation"
POINT2_DIR = BASE_DIR / "Correlation (different length)"

sys.path.append(str(POINT1_DIR))
from CompareSignal import Compare_Signals


# ============================================================
# READ SIGNAL FILE
# ============================================================
def ReadSignalFile(file_name):
    indices, samples = [], []
    with open(file_name, 'r') as f:
        f.readline(); f.readline(); f.readline()      # 3 header lines
        line = f.readline()
        while line:
            parts = line.strip().split()
            if len(parts) == 2:
                indices.append(int(parts[0]))
                samples.append(float(parts[1]))
                line = f.readline()
            else:
                break
    return indices, samples


# ============================================================
# HELPERS
# ============================================================
def _normalization_factor(signal1, signal2):
    if len(signal1) == 0 or len(signal2) == 0:
        raise ValueError("Signals cannot be empty")
    denominator = math.sqrt(sum(x ** 2 for x in signal1) *
                            sum(y ** 2 for y in signal2))
    if denominator == 0:
        raise ValueError("Cannot normalize zero-energy signals")
    return denominator


# ============================================================
# POINT 1: NORMALIZED CROSS-CORRELATION (same length)
# r12(j) = (1/N) * sum x1(n) * x2((n + j) mod N)
# p12(j) = r12(j) / ((1/N) * sqrt(sum x1^2 * sum x2^2))
# (the 1/N cancels, so we divide the raw sum by sqrt(E1 * E2))
# ============================================================
def NormalizedCrossCorrelation(signal1, signal2):
    if len(signal1) != len(signal2):
        raise ValueError("Signals must have the same length")

    N = len(signal1)
    denominator = _normalization_factor(signal1, signal2)

    indices, samples = [], []
    for j in range(N):
        total = sum(signal1[n] * signal2[(n + j) % N] for n in range(N))
        indices.append(j)
        samples.append(total / denominator)
    return indices, samples


def NormalizedAutoCorrelation(signal):
    return NormalizedCrossCorrelation(signal, signal)


# ============================================================
# POINT 2: PERIODIC CROSS-CORRELATION (different lengths)
# Zero-pad both signals to N1 + N2 - 1, then do circular correlation.
# ============================================================
def PeriodicCrossCorrelation(signal1, signal2):
    denominator = _normalization_factor(signal1, signal2)

    N = len(signal1) + len(signal2) - 1
    x = list(signal1) + [0] * (N - len(signal1))
    y = list(signal2) + [0] * (N - len(signal2))

    indices, samples = [], []
    for j in range(N):
        total = sum(x[n] * y[(n + j) % N] for n in range(N))
        indices.append(j)
        samples.append(total / denominator)
    return indices, samples


# ============================================================
# POINT 3: TIME DELAY ANALYSIS
# 1) calculate correlation  2) max |correlation|
# 3) save its lag j         4) delay = j * Ts
# ============================================================
def TimeDelayAnalysis(signal1, signal2, Ts):
    if Ts <= 0:
        raise ValueError("Ts must be positive")

    if len(signal1) == len(signal2):
        lags, correlation = NormalizedCrossCorrelation(signal1, signal2)
    else:
        lags, correlation = PeriodicCrossCorrelation(signal1, signal2)

    max_index = max(range(len(correlation)), key=lambda i: abs(correlation[i]))
    j = lags[max_index]          # lag == index (0, 1, 2, ...)
    return j, j * Ts


# ============================================================
# COMPARISON (Point 2)
# ============================================================
def CompareSignals(expected_file, your_indices, your_samples):
    expected_indices, expected_samples = ReadSignalFile(expected_file)

    if len(expected_indices) != len(your_indices) or \
       len(expected_samples) != len(your_samples):
        print("Correlation test failed: different length")
        return
    if list(your_indices) != expected_indices:
        print("Correlation test failed: different indices")
        return
    for a, e in zip(your_samples, expected_samples):
        if abs(a - e) >= 0.01:
            print("Correlation test failed: different values")
            return
    print("Correlation test passed successfully")


# ============================================================
# TESTS
# ============================================================
def TestPoint1():
    print("\n========== POINT 1 TEST ==========")
    _, s1 = ReadSignalFile(POINT1_DIR / "Corr_input signal1.txt")
    _, s2 = ReadSignalFile(POINT1_DIR / "Corr_input signal2.txt")

    idx, smp = NormalizedCrossCorrelation(s1, s2)
    print(idx); print(smp)
    Compare_Signals(str(POINT1_DIR / "CorrOutput.txt"), idx, smp)

    a_idx, a_smp = NormalizedAutoCorrelation(s1)
    print("Auto-correlation:", a_smp)


def TestPoint2():
    print("\n========== POINT 2 TEST ==========")
    _, s1 = ReadSignalFile(POINT2_DIR / "Corr_input signal1.txt")
    _, s2 = ReadSignalFile(POINT2_DIR / "Corr_input signal2.txt")

    idx, smp = PeriodicCrossCorrelation(s1, s2)
    print(idx); print(smp)
    CompareSignals(POINT2_DIR / "CorrOutput.txt", idx, smp)


def TestPoint3():
    # No test file for time delay -> self-made check:
    # x2 is x1 delayed by 3 samples, Ts = 0.5 -> expected j = 3, delay = 1.5
    print("\n========== POINT 3 TEST ==========")
    x1 = [1, 2, 3, 0, 0, 0, 0, 0]
    x2 = [0, 0, 0, 1, 2, 3, 0, 0]
    j, delay = TimeDelayAnalysis(x1, x2, 0.5)
    print("lag =", j, " delay =", delay)
    print("Time delay test", "passed" if (j == 3 and delay == 1.5) else "FAILED")


if __name__ == "__main__":
    TestPoint1()
    TestPoint2()
    TestPoint3()
