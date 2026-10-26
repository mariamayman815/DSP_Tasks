import math


# --------------------------------------------------
# Task 3 - Read Signal File
# --------------------------------------------------

def ReadSignalFile(file_name):
    indices = []
    samples = []

    with open(file_name, "r") as file:
        file.readline()
        file.readline()
        file.readline()

        for line in file:
            parts = line.split()

            if len(parts) >= 2:
                try:
                    index = int(parts[0])
                    sample = float(parts[1])
                    indices.append(index)
                    samples.append(sample)
                except ValueError:
                    continue

    return indices, samples


def FourierTransform(values, inverse=False):
    N = len(values)
    result = []

    direction = 1 if inverse else -1

    for k in range(N):
        total = 0

        for n in range(N):
            angle = (2 * math.pi * k * n) / N
            twiddle = complex(
                math.cos(angle),
                direction * math.sin(angle)
            )

            total += complex(values[n]) * twiddle

        if inverse:
            total = total / N
            result.append(total.real)
        else:
            result.append(total)

    return result



# --------------------------------------------------
# DFT
# --------------------------------------------------

def DFT(signal):
    return FourierTransform(signal, inverse=False)



# --------------------------------------------------
# Analyze DFT
# --------------------------------------------------

def AnalyzeDFT(frequency_components, sampling_frequency):
    N = len(frequency_components)

    if N == 0:
        return [], [], [], []

    frequencies = []
    amplitudes = []
    phases = []

    for k in range(N):
        component = frequency_components[k]

        if k <= N // 2:
            frequency = k * sampling_frequency / N
        else:
            frequency = (k - N) * sampling_frequency / N

        amplitude = abs(component)
        phase = math.atan2(component.imag, component.real)

        frequencies.append(frequency)
        amplitudes.append(amplitude)
        phases.append(phase)

    max_amplitude = max(amplitudes)

    if max_amplitude != 0:
        normalized_amplitudes = [
            amplitude / max_amplitude
            for amplitude in amplitudes
        ]
    else:
        normalized_amplitudes = [0.0] * N

    dominant_frequencies = []

    for k in range(N):
        if normalized_amplitudes[k] > 0.5:
            dominant_frequencies.append({
                "index": k,
                "frequency": frequencies[k],
                "amplitude": normalized_amplitudes[k],
                "phase": phases[k]
            })

    return (
        frequencies,
        normalized_amplitudes,
        phases,
        dominant_frequencies
    )


# --------------------------------------------------
# Create Complex Component
# --------------------------------------------------

def CreateComplexComponent(amplitude, phase):
    real_part = amplitude * math.cos(phase)
    imaginary_part = amplitude * math.sin(phase)

    return complex(real_part, imaginary_part)


# --------------------------------------------------
# Modify Amplitude and Phase
# --------------------------------------------------

def ModifyAmplitudeAndPhase(
    frequency_components,
    index,
    modification_type,
    new_value
):
    N = len(frequency_components)

    if N == 0 or index < 0 or index >= N:
        raise ValueError("Invalid component index")

    if modification_type not in ("amplitude", "phase"):
        raise ValueError("Type must be amplitude or phase")

    if modification_type == "amplitude" and new_value < 0:
        raise ValueError("Amplitude cannot be negative")

    counterpart_index = (-index) % N

    component = frequency_components[index]
    amplitude = abs(component)
    phase = math.atan2(component.imag, component.real)

    if modification_type == "amplitude":
        frequency_components[index] = CreateComplexComponent(
            new_value, phase
        )

        if counterpart_index != index:
            counterpart_phase = -math.atan2(
                frequency_components[counterpart_index].imag,
                frequency_components[counterpart_index].real
            )

            frequency_components[counterpart_index] = (
                CreateComplexComponent(new_value, counterpart_phase)
            )

    else:
        if counterpart_index == index:
            raise ValueError(
                "Phase cannot be modified for DC or Nyquist components"
            )

        frequency_components[index] = CreateComplexComponent(
            amplitude, new_value
        )

        frequency_components[counterpart_index] = (
            CreateComplexComponent(
                abs(frequency_components[counterpart_index]),
                -new_value
            )
        )

    return frequency_components


# --------------------------------------------------
# Remove DC Component
# --------------------------------------------------

def RemoveDC(frequency_components):
    if not frequency_components:
        return frequency_components

    frequency_components[0] = complex(0.0, 0.0)

    return frequency_components


# --------------------------------------------------
# IDFT
# --------------------------------------------------

def IDFT(frequencies):
    return FourierTransform(frequencies, inverse=True)








