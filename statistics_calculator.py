
def statistics_calculator():

    try:
        numbers = list(map(float, input(
            "\nEnter numbers separated by spaces: "
        ).split()))

        if not numbers:
            print("Please enter at least one number!")
            return

    except ValueError:
        print("Invalid input! Enter numbers only.")
        return

    n = len(numbers)

    # Mean
    total = 0

    for num in numbers:
        total += num

    mean = total / n
    print("\nMean:", mean)

    # Median
    sorted_numbers = sorted(numbers)

    if n % 2 == 1:
        median = sorted_numbers[n // 2]
    else:
        median = (
            sorted_numbers[n // 2 - 1] +
            sorted_numbers[n // 2]
        ) / 2

    print("Median:", median)

    # Mode
    frequency = {}

    for num in numbers:
        frequency[num] = frequency.get(num, 0) + 1

    max_frequency = max(frequency.values())

    if max_frequency == 1:
        print("Mode: No mode")
    else:
        modes = []

        for num, count in frequency.items():
            if count == max_frequency:
                modes.append(num)

        print("Mode:", modes)

    # Population Variance
    squared_differences = 0

    for num in numbers:
        difference = num - mean
        squared_differences += difference ** 2

    variance = squared_differences / n
    print("Population Variance:", variance)

    # Population Standard Deviation
    std_dev = variance ** 0.5
    print("Population Standard Deviation:", std_dev)

    # Sample Variance and Standard Deviation
    if n > 1:
        sample_variance = squared_differences / (n - 1)
        sample_std_dev = sample_variance ** 0.5

        print("Sample Variance:", sample_variance)
        print("Sample Standard Deviation:", sample_std_dev)

    else:
        print("Sample Variance: Not possible")
        print("Sample Standard Deviation: Not possible")

    # Minimum
    minimum = min(numbers)
    print("Minimum:", minimum)

    # Maximum
    maximum = max(numbers)
    print("Maximum:", maximum)

    # Range
    data_range = maximum - minimum
    print("Range:", data_range)
