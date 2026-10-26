def SignalsAreEqual(
    TaskName,
    given_output_filePath,
    Your_indices,
    Your_samples
):
    expected_indices = []
    expected_samples = []

    with open(given_output_filePath, "r") as f:
        f.readline()
        f.readline()
        f.readline()

        for line in f:
            parts = line.split()

            if len(parts) != 2:
                break

            try:
                expected_indices.append(int(parts[0]))
                expected_samples.append(float(parts[1]))
            except ValueError:
                continue

    if (
        len(expected_samples) != len(Your_samples)
        or len(expected_indices) != len(Your_indices)
    ):
        print(
            TaskName
            + " Test case failed: signal lengths do not match."
        )
        return False

    for i in range(len(Your_indices)):
        if Your_indices[i] != expected_indices[i]:
            print(
                TaskName
                + " Test case failed: indices do not match."
            )
            return False

    for i in range(len(expected_samples)):
        if abs(Your_samples[i] - expected_samples[i]) >= 0.01:
            print(
                TaskName
                + " Test case failed: sample values do not match."
            )
            return False

    print(TaskName + " Test case passed successfully")
    return True