
def analyze_number():

    try:
        n = int(input("\nEnter a number: "))
    except ValueError:
        print("Please enter a valid integer!")
        return

    # Positive, Negative or Zero
    if n > 0:
        print("Positive Number")
    elif n < 0:
        print("Negative Number")
    else:
        print("Zero")

    # Even or Odd
    if n % 2 == 0:
        print("Even Number")
    else:
        print("Odd Number")

    temp = abs(n)

    # Count digits
    count = 0
    if temp == 0:
        count = 1
    else:
        while temp > 0:
            count += 1
            temp //= 10

    print("Number of digits:", count)

    # Sum of digits
    temp = abs(n)
    digit_sum = 0

    while temp > 0:
        digit = temp % 10
        digit_sum += digit
        temp //= 10

    print("Sum of digits:", digit_sum)

    # Even and Odd digit count
    temp = abs(n)
    even_count = 0
    odd_count = 0

    while temp > 0:
        digit = temp % 10

        if digit % 2 == 0:
            even_count += 1
        else:
            odd_count += 1

        temp //= 10

    print("Even digits:", even_count)
    print("Odd digits:", odd_count)

    # Reverse number
    temp = abs(n)
    reverse = 0

    while temp > 0:
        digit = temp % 10
        reverse = reverse * 10 + digit
        temp //= 10

    if n < 0:
        reverse = -reverse

    print("Reverse number:", reverse)

    # Palindrome check
    if n >= 0 and n == reverse:
        print("Palindrome Number")
    else:
        print("Not a Palindrome Number")
