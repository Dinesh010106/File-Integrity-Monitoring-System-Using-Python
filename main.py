
from monitor import create_baseline, check_integrity

def main():

    print("====================================")
    print("   FILE INTEGRITY MONITORING SYSTEM")
    print("====================================")

    while True:

        print("\n1. Create Baseline")
        print("2. Check File Integrity")
        print("3. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            create_baseline()

        elif choice == "2":
            check_integrity()

        elif choice == "3":
            print("Exiting Security Monitoring System...")
            break

        else:
            print("Invalid choice! Try again.")


if __name__ == "__main__":
    main()
