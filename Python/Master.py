import os
import subprocess

def find_scripts(base_path, max_depth):
    scripts = []
    for root, dirs, files in os.walk(base_path):
        depth = root[len(base_path):].count(os.sep)
        if depth > max_depth:
            dirs[:] = []  # Don't descend further
            continue
        for file in files:
            if file.endswith(".py") and file != os.path.basename(__file__):
                rel_path = os.path.relpath(os.path.join(root, file), base_path)
                scripts.append(rel_path)
    return sorted(scripts)

def main():
    try:
        depth = int(input("Enter number of directory levels to scan (0 = current folder): "))
    except ValueError:
        print("Invalid input. Defaulting to 0.")
        depth = 0

    while True:
        scripts = find_scripts(".", max_depth=depth)
        if not scripts:
            print("No Python scripts found.")
            break

        print("\n=== Script Launcher ===")
        for i, script in enumerate(scripts, 1):
            print(f"{i}. {script}")
        print("0. Exit")

        choice = input("Select a script to run: ").strip()
        if choice == "0":
            print("Goodbye!")
            break

        try:
            index = int(choice) - 1
            script = scripts[index]
            print(f"\nRunning: {script}\n")
            subprocess.run(["python", script])
        except (IndexError, ValueError):
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
