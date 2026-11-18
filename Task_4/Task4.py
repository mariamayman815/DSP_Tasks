
from pathlib import Path
import sys


<<<<<<< HEAD
=======

>>>>>>> 5a1b63b (slight changes in task_4)
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
TEST_DIR = BASE_DIR / "TestCases"

TASK1_DIR = BASE_DIR.parent / "Task_1"
TASK3_DIR = BASE_DIR.parent / "Task_3"

MOVING_AVERAGE_DIR = TEST_DIR / "Moving Average"
SHIFT_FOLD_DIR = TEST_DIR / "Shifting and Folding"
CONVOLUTION_DIR = TEST_DIR / "Convolution"

DC_DIR = (
    TASK3_DIR
    / "TestCases3"
    / "Remove DC component"
)



# REQUIRED IMPORTS
# ============================================================

sys.path.append(str(TASK1_DIR))
sys.path.append(str(SHIFT_FOLD_DIR))
sys.path.append(str(CONVOLUTION_DIR))
sys.path.append(str(DC_DIR))

from Task1Test import ReadSignalFile
from Shift_Fold_Signal import Shift_Fold_Signal
from ConvTest import ConvTest
from CompareSignals import SignalsAreEqual


<<<<<<< HEAD
=======

>>>>>>> 5a1b63b (slight changes in task_4)
# TIME DOMAIN FUNCTIONS
# ============================================================

def MovingAverage(InputSignal, WindowSize):

    if not isinstance(WindowSize, int) or WindowSize <= 0:
        raise ValueError("WindowSize must be a positive integer")

    if WindowSize > len(InputSignal):
        raise ValueError("WindowSize cannot exceed signal length")

    OutputIndices = []
    OutputSamples = []

    for i in range(len(InputSignal) - WindowSize + 1):

        average = sum(
            InputSignal[i:i + WindowSize]
        ) / WindowSize

        OutputIndices.append(i)
        OutputSamples.append(average)

    return OutputIndices, OutputSamples


def FirstDerivative(InputIndices, InputSamples):
    if len(InputIndices) != len(InputSamples):
        raise ValueError("Indices and Samples must have the same length")

    OutputIndices = []
    OutputSamples = []

    for i in range(1, len(InputSamples)):
        OutputIndices.append(InputIndices[i])

        OutputSamples.append(
            InputSamples[i] - InputSamples[i - 1]
        )

    return OutputIndices, OutputSamples


def SecondDerivative(InputIndices, InputSamples):
    if len(InputIndices) != len(InputSamples):
        raise ValueError("Indices and Samples must have the same length")

    OutputIndices = []
    OutputSamples = []

    for i in range(1, len(InputSamples) - 1):
        OutputIndices.append(InputIndices[i])

        OutputSamples.append(
            InputSamples[i + 1]
            - 2 * InputSamples[i]
            + InputSamples[i - 1]
        )

    return OutputIndices, OutputSamples



def ShiftSignal(InputIndices, InputSamples, k):
    OutputIndices = [
        n + k for n in InputIndices
    ]

    OutputSamples = InputSamples.copy()

    return OutputIndices, OutputSamples


def FoldSignal(InputIndices, InputSamples):
    OutputIndices = [
        -n for n in InputIndices
    ]

    Pairs = sorted(
        zip(OutputIndices, InputSamples)
    )

    OutputIndices = [
        index for index, sample in Pairs
    ]

    OutputSamples = [
        sample for index, sample in Pairs
    ]

    return OutputIndices, OutputSamples


def ShiftFoldedSignal(InputIndices, InputSamples, k):
    FoldedIndices, FoldedSamples = FoldSignal(
        InputIndices,
        InputSamples
    )

    return ShiftSignal(
        FoldedIndices,
        FoldedSamples,
        k
    )


def RemoveDC(InputSignal):
    if not InputSignal:
        return []

    mean_value = sum(InputSignal) / len(InputSignal)

    return [
        sample - mean_value
        for sample in InputSignal
    ]


def Convolution(
    InputIndices1,
    InputSamples1,
    InputIndices2,
    InputSamples2
):
    OutputIndices = []
    OutputSamples = []

    if not InputIndices1 or not InputIndices2:
        return OutputIndices, OutputSamples

    StartIndex = (
        InputIndices1[0] + InputIndices2[0]
    )

    EndIndex = (
        InputIndices1[-1] + InputIndices2[-1]
    )

    for n in range(StartIndex, EndIndex + 1):
        total = 0

        for i in range(len(InputIndices1)):
            index2 = n - InputIndices1[i]

            if index2 in InputIndices2:
                j = InputIndices2.index(index2)

                total += (
                    InputSamples1[i]
                    * InputSamples2[j]
                )

        OutputIndices.append(n)
        OutputSamples.append(total)

    return OutputIndices, OutputSamples


<<<<<<< HEAD
=======

>>>>>>> 5a1b63b (slight changes in task_4)
# MOVING AVERAGE TESTS
# ============================================================

def CompareMovingAverage(
    expected_file,
    Your_indices,
    Your_samples
):
    expected_indices, expected_samples = (
        ReadSignalFile(expected_file)
    )

    if (
        len(expected_indices) != len(Your_indices)
        or len(expected_samples) != len(Your_samples)
    ):
        print(
            "Moving Average test failed: different length"
        )
        return

    if Your_indices != expected_indices:
        print(
            "Moving Average test failed: different indices"
        )
        return

    for actual, expected in zip(
        Your_samples,
        expected_samples
    ):
        if abs(actual - expected) >= 0.01:
            print(
                "Moving Average test failed: different values"
            )
            return

    print("Moving Average test passed successfully")


def TestMovingAverage():
    print("\n========== MOVING AVERAGE TESTS ==========")

    # Official Test 1
    _, signal_samples = ReadSignalFile(
        str(TASK1_DIR / "input" / "Signal1.txt")
    )

    indices, samples = MovingAverage(
        signal_samples,
        3
    )

    CompareMovingAverage(
        str(
            MOVING_AVERAGE_DIR
            / "OutMovAvgTest1.txt"
        ),
        indices,
        samples
    )

    # Official Test 2
    _, signal_samples = ReadSignalFile(
        str(TASK1_DIR / "input" / "Signal2.txt")
    )

    indices, samples = MovingAverage(
        signal_samples,
        5
    )

    CompareMovingAverage(
        str(
            MOVING_AVERAGE_DIR
            / "OutMovAvgTest2.txt"
        ),
        indices,
        samples
    )



# SHIFTING AND FOLDING TESTS
# ============================================================

def TestShiftingAndFolding():
    print("\n========== SHIFTING AND FOLDING TESTS ==========")

    InputIndices, InputSamples = ReadSignalFile(
        str(SHIFT_FOLD_DIR / "input_fold.txt")
    )

    # Official Test 1: Folding
    FoldedIndices, FoldedSamples = FoldSignal(
        InputIndices,
        InputSamples
    )

    Shift_Fold_Signal(
        str(SHIFT_FOLD_DIR / "Output_fold.txt"),
        FoldedIndices,
        FoldedSamples
    )

    # Official Test 2: Folding and shifting by +500
    Indices, Samples = ShiftFoldedSignal(
        InputIndices,
        InputSamples,
        500
    )

    Shift_Fold_Signal(
        str(
            SHIFT_FOLD_DIR
            / "Output_ShifFoldedby500.txt"
        ),
        Indices,
        Samples
    )

    # Official Test 3: Folding and shifting by -500
    Indices, Samples = ShiftFoldedSignal(
        InputIndices,
        InputSamples,
        -500
    )

    Shift_Fold_Signal(
        str(
            SHIFT_FOLD_DIR
            / "Output_ShiftFoldedby-500.txt"
        ),
        Indices,
        Samples
    )



<<<<<<< HEAD
#REMOVE DC TEST
=======
# REMOVE DC TEST
>>>>>>> 5a1b63b (slight changes in task_4)
# ============================================================

def TestRemoveDC():
    print("\n========== REMOVE DC TEST ==========")

    input_file = DC_DIR / "DC_component_input.txt"
    expected_file = DC_DIR / "DC_component_output.txt"

    indices, signal = ReadSignalFile(
        str(input_file)
    )

    result_signal = RemoveDC(signal)

    return SignalsAreEqual(
        "Remove DC",
        str(expected_file),
        indices,
        result_signal
    )



<<<<<<< HEAD
#CONVOLUTION TEST
=======
# CONVOLUTION TEST
>>>>>>> 5a1b63b (slight changes in task_4)
# ============================================================

def TestConvolution():
    print("\n========== CONVOLUTION TEST ==========")

    Indices1, Samples1 = ReadSignalFile(
        str(
            CONVOLUTION_DIR
            / "Input_conv_Sig1.txt"
        )
    )

    Indices2, Samples2 = ReadSignalFile(
        str(
            CONVOLUTION_DIR
            / "Input_conv_Sig2.txt"
        )
    )

    ConvIndices, ConvSamples = Convolution(
        Indices1,
        Samples1,
        Indices2,
        Samples2
    )

    ConvTest(
        ConvIndices,
        ConvSamples
    )



<<<<<<< HEAD
=======


>>>>>>> 5a1b63b (slight changes in task_4)
# RUN TESTS
# ============================================================

if __name__ == "__main__":
    TestMovingAverage()
    TestShiftingAndFolding()
    TestRemoveDC()
    TestConvolution()


