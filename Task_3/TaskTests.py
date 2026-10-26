import math
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TEST_DIR = BASE_DIR / "TestCases3"

DFT_DIR = TEST_DIR / "Test Cases" / "DFT"
IDFT_DIR = TEST_DIR / "Test Cases" / "IDFT"
DC_DIR = TEST_DIR / "Remove DC component"

# Import the solution functions
from Task3 import DFT, IDFT, RemoveDC, ReadSignalFile

# Import the original comparison functions provided by the doctor
sys.path.insert(0, str(TEST_DIR / "Test Cases"))
sys.path.insert(0, str(DC_DIR))

from signalcompare import (
    SignalComapreAmplitude,
    SignalComaprePhaseShift
)

from CompareSignals import SignalsAreEqual


def read_amplitude_phase(file_path):
    amplitudes = []
    phases = []

    with open(file_path, "r") as file:
        file.readline()
        file.readline()
        file.readline()

        for line in file:
            parts = line.split()

            if len(parts) >= 2:
                amplitudes.append(float(parts[0].rstrip("fF")))
                phases.append(float(parts[1].rstrip("fF")))

    return amplitudes, phases


def test_dft():
    print("\n--- DFT Test ---")

    input_file = DFT_DIR / "input_Signal_DFT.txt"
    expected_file = DFT_DIR / "Output_Signal_DFT_A,Phase.txt"

    _, signal = ReadSignalFile(str(input_file))
    expected_amplitudes, expected_phases = read_amplitude_phase(
        expected_file
    )

    components = DFT(signal)

    actual_amplitudes = [abs(component) for component in components]
    actual_phases = [
        math.atan2(component.imag, component.real)
        for component in components
    ]

    amplitude_ok = SignalComapreAmplitude(
        expected_amplitudes, actual_amplitudes
    )

    phase_ok = SignalComaprePhaseShift(
        expected_phases, actual_phases
    )

    print("Amplitude:", "PASS" if amplitude_ok else "FAIL")
    print("Phase:", "PASS" if phase_ok else "FAIL")

    return amplitude_ok and phase_ok


def test_idft():
    print("\n--- IDFT Test ---")

    input_file = IDFT_DIR / "Input_Signal_IDFT_A,Phase.txt"
    expected_file = IDFT_DIR / "Output_Signal_IDFT.txt"

    amplitudes, phases = read_amplitude_phase(input_file)

    components = [
        complex(
            amplitude * math.cos(phase),
            amplitude * math.sin(phase)
        )
        for amplitude, phase in zip(amplitudes, phases)
    ]

    reconstructed_signal = IDFT(components)

    _, expected_signal = ReadSignalFile(str(expected_file))

    result = SignalComapreAmplitude(
        expected_signal, reconstructed_signal
    )

    print("IDFT:", "PASS" if result else "FAIL")

    return result


def test_remove_dc():
    print("\n--- Remove DC Test ---")

    input_file = DC_DIR / "DC_component_input.txt"
    expected_file = DC_DIR / "DC_component_output.txt"

    indices, signal = ReadSignalFile(str(input_file))

    components = DFT(signal)
    RemoveDC(components)
    result_signal = IDFT(components)

    result = SignalsAreEqual(
        "Remove DC",
        str(expected_file),
        indices,
        result_signal
    )

    return result


if __name__ == "__main__":
    results = [
        test_dft(),
        test_idft(),
        test_remove_dc()
    ]

    print("\n========== FINAL RESULTS ==========")
    print(f"Passed: {sum(results)}/{len(results)}")

    if all(results):
        print("All tests passed successfully!")
    else:
        print("Some tests failed. Check the results above.")