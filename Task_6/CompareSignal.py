"""Signal comparison helper used by the FIR official test cases."""
from pathlib import Path


def Compare_Signals(file_name, Your_indices, Your_samples, test_name="FIR"):
    expected_indices, expected_samples = [], []
    with open(file_name, "r", encoding="utf-8-sig") as stream:
        stream.readline()
        stream.readline()
        stream.readline()
        for line in stream:
            parts = line.split()
            if len(parts) != 2:
                continue
            try:
                expected_indices.append(int(float(parts[0])))
                expected_samples.append(float(parts[1]))
            except ValueError:
                continue

    print("Current Output Test file is:")
    print(file_name)
    if len(expected_samples) != len(Your_samples) or len(expected_indices) != len(Your_indices):
        print(f"{test_name} test case failed: different signal length")
        return False
    if list(Your_indices) != expected_indices:
        print(f"{test_name} test case failed: different indices")
        return False
    for actual, expected in zip(Your_samples, expected_samples):
        if abs(actual - expected) >= 0.01:
            print(f"{test_name} test case failed: different values")
            return False
    print(f"{test_name} test case passed successfully")
    return True
