

# Arithmetic Operations and Quantization
# ------------------------------------------------------------



# 1. IMPORTS
# ------------------------------------------------------------

import math

from Quantization.QuanTest1 import QuantizationTest1
from Quantization.QuanTest2 import QuantizationTest2



# 2. HELPER FUNCTIONS
# ------------------------------------------------------------

def ReadSignalFile(file_name):
    indices = []
    samples = []

    with open(file_name, "r") as file:
        # Skip the first 3 header lines
        file.readline()
        file.readline()
        file.readline()

        for line in file:
            parts = line.split()

            if len(parts) == 2:
                index = int(parts[0])
                sample = float(parts[1])

                indices.append(index)
                samples.append(sample)

    return indices, samples


def SignalSamplesAreEqual(
    expected_file,
    your_indices,
    your_samples,
    test_name
):
    expected_indices, expected_samples = ReadSignalFile(
        expected_file
    )

    # Check number of samples
    if len(expected_samples) != len(your_samples):
        print(test_name, "failed: different lengths")
        return

    # Check indices
    if your_indices != expected_indices:
        print(test_name, "failed: different indices")
        return

    # Check sample values
    for i in range(len(your_samples)):
        if abs(your_samples[i] - expected_samples[i]) >= 0.01:
            print(test_name, "failed: different values")
            return

    print(test_name, "passed successfully")



# 3. ARITHMETIC OPERATIONS
# ------------------------------------------------------------

def Subtraction(signal1_samples, signal2_samples):
    result_samples = []

    for i in range(len(signal1_samples)):
        result = signal1_samples[i] - signal2_samples[i]
        result_samples.append(result)

    return result_samples


def Squaring(signal_samples):
    result_samples = []

    for i in range(len(signal_samples)):
        result = signal_samples[i] ** 2
        result_samples.append(result)

    return result_samples


def Normalization(signal_samples, new_min, new_max):
    result_samples = []

    old_min = min(signal_samples)
    old_max = max(signal_samples)

    # Avoid division by zero
    if old_max == old_min:
        print("Normalization failed: all samples have the same value")
        return []

    for i in range(len(signal_samples)):
        result = (
            (signal_samples[i] - old_min)
            / (old_max - old_min)
        ) * (new_max - new_min) + new_min

        result_samples.append(result)

    return result_samples


def Accumulation(signal_samples):
    result_samples = []
    total = 0

    for i in range(len(signal_samples)):
        total = total + signal_samples[i]
        result_samples.append(total)

    return result_samples



# 4. QUANTIZATION
# ------------------------------------------------------------

def Quantization(signal_samples, number_of_levels):
    quantized_values = []
    encoded_values = []
    interval_indices = []
    sampled_errors = []

    # Find minimum and maximum values
    minimum = min(signal_samples)
    maximum = max(signal_samples)

    # Calculate step size
    delta = (maximum - minimum) / number_of_levels

    # Number of bits required to encode the levels
    number_of_bits = math.ceil(math.log2(number_of_levels))

    for sample in signal_samples:

        # Find the interval index (zero-based internally)
        interval_index = int((sample - minimum) / delta)

        # Handle the maximum sample
        if interval_index >= number_of_levels:
            interval_index = number_of_levels - 1

        # Calculate the midpoint of the interval
        quantized_value = (
            minimum + (interval_index + 0.5) * delta
        )

        # Encode the interval index in binary
        encoded_value = format(
            interval_index,
            f"0{number_of_bits}b"
        )

        # Calculate quantization error
        sampled_error = quantized_value - sample

        # Store results
        interval_indices.append(interval_index + 1)
        encoded_values.append(encoded_value)
        quantized_values.append(quantized_value)
        sampled_errors.append(sampled_error)

    return (
        interval_indices,
        encoded_values,
        quantized_values,
        sampled_errors
    )



# 5. MAIN PROGRAM
# ------------------------------------------------------------

if __name__ == "__main__":

    
    #READ INPUT SIGNALS
    # --------------------------------------------------------

    signal1_indices, signal1_samples = ReadSignalFile(
        r"D:\DSP_Tasks\Task_1\input\Signal1.txt"
    )

    signal2_indices, signal2_samples = ReadSignalFile(
        r"D:\DSP_Tasks\Task_1\input\Signal2.txt"
    )

    
    # SUBTRACTION
    # --------------------------------------------------------

    # The expected output matches Signal 2 - Signal 1.
    subtraction_result = Subtraction(
        signal2_samples,
        signal1_samples
    )

    SignalSamplesAreEqual(
        r"D:\DSP_Tasks\Task_2\OUTPUT Arithmetic operations\signal1-signal2.txt",
        signal1_indices,
        subtraction_result,
        "Subtraction"
    )


    # SQUARING SIGNAL 1
    # --------------------------------------------------------

    squaring_result = Squaring(signal1_samples)

    SignalSamplesAreEqual(
        r"D:\DSP_Tasks\Task_2\OUTPUT Arithmetic operations\Output squaring signal 1.txt",
        signal1_indices,
        squaring_result,
        "Squaring Signal 1"
    )

    
    # NORMALIZATION
    # --------------------------------------------------------

    # Normalize Signal 1 from -1 to 1
    normalization_result1 = Normalization(
        signal1_samples,
        -1,
        1
    )

    SignalSamplesAreEqual(
        r"D:\DSP_Tasks\Task_2\OUTPUT Arithmetic operations\normalize of signal 1 (from -1 to 1)-- output.txt",
        signal1_indices,
        normalization_result1,
        "Normalization Signal 1"
    )

    # Normalize Signal 2 from 0 to 1
    normalization_result2 = Normalization(
        signal2_samples,
        0,
        1
    )

    SignalSamplesAreEqual(
        r"D:\DSP_Tasks\Task_2\OUTPUT Arithmetic operations\normlize signal 2 (from 0 to 1 )-- output.txt",
        signal2_indices,
        normalization_result2,
        "Normalization Signal 2"
    )

    
    #  ACCUMULATION SIGNAL 1
    # --------------------------------------------------------

    accumulation_result = Accumulation(signal1_samples)

    SignalSamplesAreEqual(
        r"D:\DSP_Tasks\Task_2\OUTPUT Arithmetic operations\output accumulation for signal1.txt",
        signal1_indices,
        accumulation_result,
        "Accumulation Signal 1"
    )

    
    #  QUANTIZATION TEST CASE 1
    # --------------------------------------------------------

    quant1_indices, quant1_samples = ReadSignalFile(
        r"D:\DSP_Tasks\Task_2\Quantization\Quan1_input.txt"
    )

    # 3 bits = 2^3 = 8 levels
    (
        quant1_interval_indices,
        quant1_encoded_values,
        quant1_quantized_values,
        quant1_errors
    ) = Quantization(quant1_samples, 2 ** 3)

    QuantizationTest1(
        r"D:\DSP_Tasks\Task_2\Quantization\Quan1_Out.txt",
        quant1_encoded_values,
        quant1_quantized_values
    )

    
    #  QUANTIZATION TEST CASE 2
    # --------------------------------------------------------

    quant2_indices, quant2_samples = ReadSignalFile(
        r"D:\DSP_Tasks\Task_2\Quantization\Quan2_input.txt"
    )

    # 4 quantization levels
    (
        quant2_interval_indices,
        quant2_encoded_values,
        quant2_quantized_values,
        quant2_errors
    ) = Quantization(quant2_samples, 4)

    QuantizationTest2(
        r"D:\DSP_Tasks\Task_2\Quantization\Quan2_Out.txt",
        quant2_interval_indices,
        quant2_encoded_values,
        quant2_quantized_values,
        quant2_errors
    )









