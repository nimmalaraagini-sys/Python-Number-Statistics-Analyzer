
from number_analyzer import analyze_number
from statistics_calculator import statistics_calculator

while True:

    print("\n======================================")
    print("     PYTHON NUMBER & STATISTICS")
    print("              ANALYZER")
    print("======================================")

    print("1. Number Analyzer")
    print("2. Statistics Calculator")
    print("3. Exit")

    choice = input("\nEnter your choice: ")

    if choice == "1":
        analyze_number()

    elif choice == "2":
        statistics_calculator()

    elif choice == "3":
        print("\nThank you for using our project!")
        break

    else:
        print("\nInvalid choice! Enter 1, 2 or 3.")
