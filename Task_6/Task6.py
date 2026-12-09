from pathlib import Path
import math
import sys

# ============================================================
# PATHS
# ============================================================
BASE_DIR = Path(__file__).resolve().parent
TEST_DIR = BASE_DIR / "FIR test cases"

sys.path.append(str(BASE_DIR))
from CompareSignal import Compare_Signals


# ============================================================
# READ SIGNAL FILE  (3 header lines, then "index sample")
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


def ReadFilterSpecifications(file_name):
    """Parses 'Key = Value' lines (FilterType, FS, StopBandAttenuation,
    FC, F1, F2, TransitionBand)."""
    specs = {}
    with open(file_name, 'r') as f:
        for line in f:
            if '=' not in line:
                continue
            key, value = line.split('=', 1)
            key, value = key.strip(), value.strip()
            specs[key] = value if key == "FilterType" else float(value)
    return specs


def SaveSignalFile(file_name, indices, samples):
    """Same layout as the doctor's files: 0 / 0 / N then 'n value'."""
    with open(file_name, 'w') as f:
        f.write("0\n0\n%d\n" % len(samples))
        for n, v in zip(indices, samples):
            f.write("%d %.10g\n" % (n, v))


# ============================================================
# STEP 1: CHOOSE THE WINDOW  (from stop-band attenuation)
#   name         min As(dB)   transition width * N
#   Rectangular     21             0.9
#   Hanning         44             3.1
#   Hamming         53             3.3
#   Blackman        74             5.5
# ============================================================

WINDOW_TABLE = [
    ("Rectangular", 21, 0.9),
    ("Hanning",     44, 3.1),
    ("Hamming",     53, 3.3),
    ("Blackman",    74, 5.5),
]


def ChooseWindow(stop_attenuation):
    for name, max_attenuation, factor in WINDOW_TABLE:
        if stop_attenuation <= max_attenuation:
            return name, factor
    raise ValueError("Stop-band attenuation above 74 dB is not supported "
                     "by the fixed windows.")


# ============================================================
# STEP 2: FILTER LENGTH N  (odd -> type 1 symmetric filter)
#   N = ceil(factor / normalized transition band)
# ============================================================
def ComputeN(factor, transition_band_normalized):
    N = math.ceil(round(factor / transition_band_normalized, 9))
    if N % 2 == 0:
        N += 1
    return N


# ============================================================
# STEP 3: WINDOW  w(n),  n = -(N-1)/2 ... (N-1)/2
# ============================================================
def WindowValue(name, n, N):
    if name == "Rectangular":
        return 1.0
    if name == "Hanning":
        return 0.5 + 0.5 * math.cos(2 * math.pi * n / N)
    if name == "Hamming":
        return 0.54 + 0.46 * math.cos(2 * math.pi * n / N)
    if name == "Blackman":
        return (0.42
                + 0.5 * math.cos(2 * math.pi * n / (N - 1))
                + 0.08 * math.cos(4 * math.pi * n / (N - 1)))
    raise ValueError("Unknown window: " + name)


# ============================================================
# STEP 4: IDEAL IMPULSE RESPONSE hd(n)   (frequencies normalized)
# ============================================================
def _lp_term(f, n):
    """2f for n=0, otherwise 2f * sin(n*w)/(n*w) with w = 2*pi*f."""
    if n == 0:
        return 2 * f
    w = 2 * math.pi * f
    return 2 * f * math.sin(n * w) / (n * w)


def IdealResponse(filter_type, n, f1, f2=None):
    if filter_type == "Low pass":
        return _lp_term(f1, n)
    if filter_type == "High pass":
        return (1 if n == 0 else 0) - _lp_term(f1, n)
    if filter_type == "Band pass":
        return _lp_term(f2, n) - _lp_term(f1, n)
    if filter_type == "Band stop":
        return (1 if n == 0 else 0) - (_lp_term(f2, n) - _lp_term(f1, n))
    raise ValueError("Unknown filter type: " + filter_type)


FILTER_TYPES = ["Low pass", "High pass", "Band pass", "Band stop"]


# ============================================================
# STEP 5: DESIGN  h(n) = hd(n) * w(n)
#   edge frequencies are moved by half the transition band:
#     LPF : fc  + TB/2          HPF : fc  - TB/2
#     BPF : f1  - TB/2, f2 + TB/2
#     BSF : f1  + TB/2, f2 - TB/2
# ============================================================
def DesignFIR(filter_type, FS, stop_attenuation, transition_band,
              FC=None, F1=None, F2=None):
    if filter_type not in FILTER_TYPES:
        raise ValueError("Unknown filter type: " + str(filter_type))
    if FS <= 0 or transition_band <= 0:
        raise ValueError("FS and the transition band must be positive")

    half = transition_band / 2.0
    if filter_type in ("Low pass", "High pass"):
        if FC is None or FC <= 0:
            raise ValueError("Cut-off frequency must be positive")
        shift = half if filter_type == "Low pass" else -half
        f1, f2 = (FC + shift) / FS, None          # normalized by FS
    else:
        if F1 is None or F2 is None or F1 <= 0 or F2 <= F1:
            raise ValueError("Need 0 < F1 < F2")
        shift = -half if filter_type == "Band pass" else half
        f1, f2 = (F1 + shift) / FS, (F2 - shift) / FS

    top = f2 if f2 is not None else f1
    if f1 <= 0 or top >= 0.5:
        raise ValueError("Adjusted edge frequencies must lie inside "
                         "(0, FS/2)")

    window_name, factor = ChooseWindow(stop_attenuation)
    N = ComputeN(factor, transition_band / FS)

    half_N = (N - 1) // 2
    indices, coefficients = [], []
    for n in range(-half_N, half_N + 1):
        indices.append(n)
        coefficients.append(IdealResponse(filter_type, n, f1, f2)
                            * WindowValue(window_name, n, N))
    return indices, coefficients, window_name, N


def DesignFromSpecs(specs):
    return DesignFIR(
        specs["FilterType"], specs["FS"], specs["StopBandAttenuation"],
        specs["TransitionBand"], FC=specs.get("FC"),
        F1=specs.get("F1"), F2=specs.get("F2"))


# ============================================================
# STEP 6: CONVOLUTION  y(n) = x(n) * h(n)
#   output starts at  x_first + h_first  (e.g. -26 for N = 53)
# ============================================================
def Convolution(indices1, samples1, indices2, samples2):
    if not indices1 or not indices2:
        return [], []
    start = indices1[0] + indices2[0]
    out = [0.0] * (len(samples1) + len(samples2) - 1)
    for i, x in enumerate(samples1):
        for j, h in enumerate(samples2):
            out[i + j] += x * h
    return list(range(start, start + len(out))), out


def ApplyFIR(signal_indices, signal_samples, filter_indices, coefficients):
    return Convolution(signal_indices, signal_samples,
                       filter_indices, coefficients)


# ============================================================
# TESTS
# ============================================================
def _run_case(case, expected_name, with_signal):
    folder = TEST_DIR / case
    specs = ReadFilterSpecifications(folder / "Filter Specifications.txt")
    idx, coeffs, window, N = DesignFromSpecs(specs)
    print("%s -> %s window, N = %d" % (case, window, N))
    if with_signal:
        x_idx, x = ReadSignalFile(folder / "ecg400.txt")
        idx, coeffs = ApplyFIR(x_idx, x, idx, coeffs)
    Compare_Signals(str(folder / expected_name), idx, coeffs)


def TestFIR():
    print("\n========== FIR FILTER TESTS ==========")
    _run_case("Testcase 1", "LPFCoefficients.txt", False)
    _run_case("Testcase 2", "ecg_low_pass_filtered.txt", True)
    _run_case("Testcase 3", "HPFCoefficients.txt", False)
    _run_case("Testcase 4", "ecg_high_pass_filtered.txt", True)
    _run_case("Testcase 5", "BPFCoefficients.txt", False)
    _run_case("Testcase 6", "ecg_band_pass_filtered.txt", True)
    _run_case("Testcase 7", "BSFCoefficients.txt", False)
    _run_case("Testcase 8", "ecg_band_stop_filtered.txt", True)


if __name__ == "__main__":
    TestFIR()
