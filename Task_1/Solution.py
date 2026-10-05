# import Task1Test

# def read_signal(fileName):

#   f=open(fileName,"r")

#   f.readline()
#   f.readline()
#   f.readline()

#   samples = []

#   for i in range(1001):
#     sample = f.readline()
#     parts = sample.split()

#     index = int(parts[0])
#     amp = int(parts[1])

#     samples.append([index, amp])

#   return samples


# signal1 = read_signal(r"D:\DSP_Tasks\Task_1\input\Signal1.txt")
# signal2 = read_signal(r"D:\DSP_Tasks\Task_1\input\Signal2.txt")
# signal3 = read_signal(r"D:\DSP_Tasks\Task_1\input\signal3.txt")

# # print(signal1[0])
# # print(signal2[0])




# result = []

# for i in range(1001):
#     index = signal1[i][0]
#     amp = signal1[i][1] + signal2[i][1]

#     result.append([index, amp])

# # print(result[0])
# # print(result[1])
# # print(result[2])



# indices = []
# samples = []

# for i in range(1001):
#     indices.append(result[i][0])
#     samples.append(result[i][1])

# result2 = []

# for i in range(1001):
#     index = signal1[i][0]
#     amp = signal1[i][1] + signal3[i][1]
#     result2.append([index, amp])

# indices2 = []
# samples2 = []

# for i in range(1001):
#     indices2.append(result2[i][0])
#     samples2.append(result2[i][1])

# # ------multiplcation----

# result3 = []

# for i in range(1001):
#     index = signal1[i][0]
#     amp = signal1[i][1] * 5
#     result3.append([index, amp])


# indices3 = []
# samples3 = []

# for i in range(1001):
#     indices3.append(result3[i][0])
#     samples3.append(result3[i][1])

# result4 = []

# for i in range(1001):
#     index = signal2[i][0]
#     amp = signal2[i][1] * 10
#     result4.append([index, amp])

# indices4 = []
# samples4 = []

# for i in range(1001):
#     indices4.append(result4[i][0])
#     samples4.append(result4[i][1])



# # print(indices[0])
# # print(indices[1])
# # print(indices[2])

# # print(samples[0])
# # print(samples[1])
# # print(samples[2])

# Task1Test.AddSignalSamplesAreEqual(
#     'Signal1.txt',
#     'Signal2.txt',
#     indices,
#     samples
# )

# Task1Test.AddSignalSamplesAreEqual(
#     'Signal1.txt',
#     'Signal3.txt',
#     indices2,
#     samples2
# )

# Task1Test.MultiplySignalByConst(
#     5,
#     indices3,
#     samples3
# )

# Task1Test.MultiplySignalByConst(
#     10,
#     indices4,
#     samples4
# )


import matplotlib.pyplot as plt


def read_signal(fileName):

    f = open(fileName, "r")

    # Skip the 3 header lines
    f.readline()
    f.readline()
    f.readline()

    samples = []

    for i in range(1001):

        sample = f.readline()
        parts = sample.split()

        index = int(parts[0])
        amp = int(parts[1])

        samples.append([index, amp])

    f.close()

    return samples


def add_signals(signal1, signal2):

    result = []

    for i in range(1001):

        index = signal1[i][0]
        amp = signal1[i][1] + signal2[i][1]

        result.append([index, amp])

    return result


def multiply_signal(signal, constant):

    result = []

    for i in range(1001):

        index = signal[i][0]
        amp = signal[i][1] * constant

        result.append([index, amp])

    return result


def split_signal(result):

    indices = []
    samples = []

    for i in range(1001):

        indices.append(result[i][0])
        samples.append(result[i][1])

    return indices, samples


def display_signal(indices, samples):

    plt.figure()

    # Continuous representation
    plt.subplot(2, 1, 1)

    plt.plot(indices, samples)

    plt.title("Continuous Representation")
    plt.xlabel("Index")
    plt.ylabel("Amplitude")

    # Discrete representation
    plt.subplot(2, 1, 2)

    plt.stem(indices, samples)

    plt.title("Discrete Representation")
    plt.xlabel("Index")
    plt.ylabel("Amplitude")

    plt.tight_layout()
    plt.show()


# Read input signals
signal1 = read_signal(
    r"D:\DSP_Tasks\Task_1\input\Signal1.txt"
)

signal2 = read_signal(
    r"D:\DSP_Tasks\Task_1\input\Signal2.txt"
)

signal3 = read_signal(
    r"D:\DSP_Tasks\Task_1\input\signal3.txt"
)


# Signal1 + Signal2
result1 = add_signals(signal1, signal2)
indices1, samples1 = split_signal(result1)


# Signal1 + Signal3
result2 = add_signals(signal1, signal3)
indices2, samples2 = split_signal(result2)


# Signal1 × 5
result3 = multiply_signal(signal1, 5)
indices3, samples3 = split_signal(result3)


# Signal2 × 10
result4 = multiply_signal(signal2, 10)
indices4, samples4 = split_signal(result4)


# Test the results
import Task1Test


Task1Test.AddSignalSamplesAreEqual(
    'Signal1.txt',
    'Signal2.txt',
    indices1,
    samples1
)

Task1Test.AddSignalSamplesAreEqual(
    'Signal1.txt',
    'Signal3.txt',
    indices2,
    samples2
)

Task1Test.MultiplySignalByConst(
    5,
    indices3,
    samples3
)

Task1Test.MultiplySignalByConst(
    10,
    indices4,
    samples4
)


# Display Signal1
indices, samples = split_signal(signal1)

display_signal(indices, samples)