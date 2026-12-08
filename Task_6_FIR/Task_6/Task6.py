
"""DSP Task 6: FIR Filter Design Using the Window Method."""

import math
from pathlib import Path


# ============================== FILE PATHS ==============================

BASE_DIR = Path(__file__).resolve().parent
TEST_DIR = BASE_DIR / "TestCases"


# ============================== FILE HANDLING ==============================

def ReadSignalFile(file_name):
    indices = []
    samples = []

    with open(file_name, "r", encoding="utf-8-sig") as file:
        for line in file:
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
        raise ValueError("The selected signal file contains no index/sample pairs.")

    return indices, samples


def ReadSpecifications(file_name):
    specifications = {}

    with open(file_name, "r", encoding="utf-8-sig") as file:
        for line in file:
            if "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip().lower().replace(" ", "")
            value = value.strip()

            try:
                specifications[key] = float(value)
            except ValueError:
                specifications[key] = value

    return specifications


def SaveCoefficients(file_name, filter_indices, coefficients):
    with open(file_name, "w", encoding="utf-8") as file:
        file.write("0\n0\n{}\n".format(len(coefficients)))

        for index, value in zip(filter_indices, coefficients):
            file.write(f"{index} {value:.12g}\n")


# ============================== WINDOW FUNCTIONS ==============================

def SelectWindow(stopband_attenuation):
    if stopband_attenuation <= 21:
        return "Rectangular", 0.9, lambda n, length: 1.0

    elif stopband_attenuation <= 44:
        return "Hanning", 3.1, lambda n, length: (
            0.5 - 0.5 * math.cos(2 * math.pi * n / (length - 1))
        )

    elif stopband_attenuation <= 53:
        return "Hamming", 3.3, lambda k, length: (
            0.54 + 0.46 * math.cos(2 * math.pi * k / length)
        )

    else:
        return "Blackman", 5.5, lambda n, length: (
            0.42
            - 0.5 * math.cos(2 * math.pi * n / (length - 1))
            + 0.08 * math.cos(4 * math.pi * n / (length - 1))
        )


# ============================== FILTER CALCULATIONS ==============================

def CalculateFilterLength(transition_normalized, order_factor):
    if not 0 < transition_normalized < 1:
        raise ValueError("Transition band must be greater than 0 and less than Fs.")

    length = math.ceil(order_factor / transition_normalized)

    if length % 2 == 0:
        length += 1

    return max(3, length)


def IdealLowPass(cutoff_normalized, k):
    if k == 0:
        return 2.0 * cutoff_normalized

    return math.sin(2 * math.pi * cutoff_normalized * k) / (math.pi * k)


def GetCutoffFrequencies(filter_type, fs, transition_band, fc, f1, f2):
    if filter_type == "low pass":
        if fc is None or not 0 < fc < fs / 2:
            raise ValueError("Cutoff frequency must be between 0 and Fs/2.")

        return [(fc + transition_band / 2) / fs]

    elif filter_type == "high pass":
        if fc is None or not 0 < fc < fs / 2:
            raise ValueError("Cutoff frequency must be between 0 and Fs/2.")

        return [(fc - transition_band / 2) / fs]

    else:
        if f1 is None or f2 is None or not 0 < f1 < f2 < fs / 2:
            raise ValueError("Band edges must satisfy 0 < F1 < F2 < Fs/2.")

        if filter_type == "band pass":
            return [
                (f1 - transition_band / 2) / fs,
                (f2 + transition_band / 2) / fs
            ]

        else:
            return [
                (f1 + transition_band / 2) / fs,
                (f2 - transition_band / 2) / fs
            ]


def CalculateIdealResponse(filter_type, cutoffs, k):
    if filter_type == "low pass":
        return IdealLowPass(cutoffs[0], k)

    elif filter_type == "high pass":
        return (
            (1.0 if k == 0 else 0.0)
            - IdealLowPass(cutoffs[0], k)
        )

    else:
        band = (
            IdealLowPass(cutoffs[1], k)
            - IdealLowPass(cutoffs[0], k)
        )

        if filter_type == "band pass":
            return band

        else:
            return (1.0 if k == 0 else 0.0) - band


def ApplySymmetry(coefficients):
    center = len(coefficients) // 2

    for i in range(center):
        average = (coefficients[i] + coefficients[-1 - i]) / 2.0

        coefficients[i] = average
        coefficients[-1 - i] = average

    return coefficients


# ============================== FIR FILTER DESIGN ==============================

def DesignFIRFilter(filter_type, fs, stopband_attenuation, transition_band,
                    fc=None, f1=None, f2=None):

    if fs <= 0 or transition_band <= 0:
        raise ValueError("Sampling frequency and transition band must be positive.")

    if stopband_attenuation <= 0:
        raise ValueError("Stop band attenuation must be positive.")

    kind = filter_type.strip().lower().replace("_", " ").replace("-", " ")

    aliases = {
        "low": "low pass",
        "lowpass": "low pass",
        "high": "high pass",
        "highpass": "high pass",
        "bandpass": "band pass",
        "bandstop": "band stop"
    }

    kind = aliases.get(kind, kind)

    valid_filters = {
        "low pass",
        "high pass",
        "band pass",
        "band stop"
    }

    if kind not in valid_filters:
        raise ValueError(
            "Filter type must be Low pass, High pass, Band pass or Band stop."
        )

    # Select window
    window_name, factor, window_function = SelectWindow(stopband_attenuation)

    # Calculate filter length
    delta_f = transition_band / fs
    length = CalculateFilterLength(delta_f, factor)

    order = length - 1
    center = order // 2

    # Calculate adjusted cutoff frequencies
    cutoffs = GetCutoffFrequencies(
        kind, fs, transition_band, fc, f1, f2
    )

    if any(c <= 0 or c >= 0.5 for c in cutoffs):
        raise ValueError(
            "Adjusted cutoff frequencies must lie between 0 and Fs/2."
        )

    # Calculate filter coefficients
    coefficients = []

    for n in range(length):
        k = n - center

        hd = CalculateIdealResponse(kind, cutoffs, k)

        window_position = k if window_name == "Hamming" else n
        window_value = window_function(window_position, length)

        coefficients.append(hd * window_value)

    # Apply symmetry
    coefficients = ApplySymmetry(coefficients)

    return {
        "filter_type": kind,
        "window": window_name,
        "N": length,
        "order": order,
        "indices": list(range(-center, center + 1)),
        "coefficients": coefficients,
        "normalized_cutoffs": cutoffs
    }


# ============================== CONVOLUTION ==============================

def Convolution(input_indices, input_samples, filter_indices, coefficients):
    if len(input_indices) != len(input_samples):
        raise ValueError("Input indices and samples must have matching lengths.")

    if len(filter_indices) != len(coefficients):
        raise ValueError("Filter indices and coefficients must have matching lengths.")

    if not input_samples or not coefficients:
        raise ValueError("Input signal and filter coefficients cannot be empty.")

    output_start = min(input_indices) + min(filter_indices)
    output_end = max(input_indices) + max(filter_indices)

    output_indices = list(range(output_start, output_end + 1))

    input_map = dict(zip(input_indices, input_samples))
    filter_map = dict(zip(filter_indices, coefficients))

    output_samples = []

    for n in output_indices:
        total = 0.0

        for k, value in filter_map.items():
            total += value * input_map.get(n - k, 0.0)

        output_samples.append(total)

    return output_indices, output_samples


# ============================== SPECIFICATIONS ==============================

def DesignFromSpecifications(specifications):
    kind = str(specifications.get("filtertype", ""))

    arguments = {
        "filter_type": kind,
        "fs": float(specifications["fs"]),
        "stopband_attenuation": float(
            specifications["stopbandattenuation"]
        ),
        "transition_band": float(specifications["transitionband"])
    }

    if kind.strip().lower().startswith(("low", "high")):
        arguments["fc"] = float(specifications["fc"])

    else:
        arguments["f1"] = float(specifications["f1"])
        arguments["f2"] = float(specifications["f2"])

    return DesignFIRFilter(**arguments)


# ============================== TESTING ==============================

def CompareTestFile(expected_file, actual_indices, actual_samples):
    from CompareSignal import Compare_Signals

    return Compare_Signals(
        str(expected_file),
        actual_indices,
        actual_samples
    )


def RunTests():
    print("\n========== FIR FILTER TESTS ==========")

    test_cases = [
        (1, "LPFCoefficients.txt", False),
        (2, "ecg_low_pass_filtered.txt", True),
        (3, "HPFCoefficients.txt", False),
        (4, "ecg_high_pass_filtered.txt", True),
        (5, "BPFCoefficients.txt", False),
        (6, "ecg_band_pass_filtered.txt", True),
        (7, "BSFCoefficients.txt", False),
        (8, "ecg_band_stop_filtered.txt", True)
    ]

    all_passed = True

    for number, expected_name, apply_filter in test_cases:

        folder = TEST_DIR / f"Testcase {number}"

        # Read filter specifications
        specifications = ReadSpecifications(
            folder / "Filter Specifications.txt"
        )

        # Design FIR filter
        designed = DesignFromSpecifications(specifications)

        # Apply convolution when required
        if apply_filter:
            signal_indices, signal_samples = ReadSignalFile(
                folder / "ecg400.txt"
            )

            actual_indices, actual_samples = Convolution(
                signal_indices,
                signal_samples,
                designed["indices"],
                designed["coefficients"]
            )

        else:
            actual_indices = designed["indices"]
            actual_samples = designed["coefficients"]

        expected_file = folder / expected_name

        print(
            f"\nTestcase {number} "
            f"({designed['filter_type']}, "
            f"{designed['window']}, N={designed['N']})"
        )

        if not expected_file.exists():
            print(f"Expected file not found: {expected_file}")
            all_passed = False
            continue

        passed = CompareTestFile(
            expected_file,
            actual_indices,
            actual_samples
        )

        if passed:
            print("FIR test passed successfully")
        else:
            print("FIR test failed")

        all_passed = all_passed and passed

    print(
        "\nALL FIR TESTS PASSED"
        if all_passed
        else "\nSOME FIR TESTS FAILED"
    )

    return all_passed


# ============================== MAIN ==============================

if __name__ == "__main__":
    RunTests()
