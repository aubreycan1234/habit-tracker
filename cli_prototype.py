
# Store our habits
habits = []


# Display the menu
def display_menu():
    print("\n===== HABIT TRACKER =====")
    print("1. Add a habit")
    print("2. View my habits")
    print("3. Mark a habit as completed")
    print("4. View my progress")
    print("5. Exit")


# Add a new habit
def add_habit():
    new_habit = input("\nWhat habit would you like to add? ")

    habit = {
        "name": new_habit,
        "completed": False
    }

    habits.append(habit)

    print(f"\n'{new_habit}' has been added!")


# Display all habits
def view_habits():
    if len(habits) == 0:
        print("\nYou haven't added any habits yet!")

    else:
        print("\n===== YOUR HABITS =====")

        for index, habit in enumerate(habits, start=1):

            if habit["completed"]:
                status = "Completed"
            else:
                status = "Not completed"

            print(f"{index}. {habit['name']} - {status}")


# Mark a habit as completed
def complete_habit():
    view_habits()

    if len(habits) == 0:
        return

    choice = int(input("\nWhich habit did you complete? "))

    if 1 <= choice <= len(habits):
        habits[choice - 1]["completed"] = True

        print("\nHabit marked as completed!")

    else:
        print("\nInvalid habit number!")


# Main application
while True:
    display_menu()

    choice = input("\nChoose an option: ")

    if choice == "1":
        add_habit()

    elif choice == "2":
        view_habits()

    elif choice == "3":
        complete_habit()

    elif choice == "4":
        print("We'll build this feature next!")

    elif choice == "5":
        print("Goodbye!")
        break

    else:
        print("Invalid option. Please try again.")
