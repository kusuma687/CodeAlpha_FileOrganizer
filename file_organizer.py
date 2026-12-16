import shutil
from pathlib import Path
from datetime import datetime

GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
RESET = "\033[0m"

CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".pptx"],
    "Spreadsheets": [".xlsx", ".xls", ".csv"],
    "Videos": [".mp4", ".avi", ".mkv"],
    "Audio": [".mp3", ".wav"],
    "Archives": [".zip", ".rar", ".7z"],
    "Programs": [".py", ".c", ".cpp", ".java", ".html"]
}

BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "activity_log.txt"


def heading():
    print(CYAN + "=" * 55)
    print("       CODEALPHA - SMART FILE ORGANIZER")
    print("=" * 55 + RESET)


def get_category(extension):
    for category, extensions in CATEGORIES.items():
        if extension.lower() in extensions:
            return category
    return "Others"


def get_folder():
    folder = Path(input("Enter folder path: ").strip().strip('"'))

    if not folder.exists() or not folder.is_dir():
        print(RED + "Invalid folder path!" + RESET)
        return None

    folder = folder.resolve()

    if folder == BASE_DIR or folder in BASE_DIR.parents:
        print(RED + "Select a separate folder, not the project folder!" + RESET)
        return None

    return folder


def get_files(folder):
    return sorted(
        file for file in folder.iterdir()
        if file.is_file() and not file.is_symlink()
    )


def preview(folder):
    files = get_files(folder)

    if not files:
        print(YELLOW + "No files found!" + RESET)
        return []

    print(CYAN + "\nORGANIZATION PREVIEW" + RESET)
    print("-" * 55)

    for file in files:
        category = get_category(file.suffix)
        print(f"{file.name} --> {category}/")

    print("-" * 55)
    print("Total files:", len(files))

    return files


def unique_destination(destination):
    counter = 1
    original = destination

    while destination.exists():
        destination = original.with_name(
            f"{original.stem}_{counter}{original.suffix}"
        )
        counter += 1

    return destination


def write_log(message):
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        file.write(f"[{time}] {message}\n")


def organize_files(folder):
    files = preview(folder)

    if not files:
        return

    confirm = input("\nProceed with organization? (yes/no): ")

    if confirm.strip().lower() != "yes":
        print(YELLOW + "Operation cancelled." + RESET)
        return

    summary = {}
    moved = 0
    failed = 0

    for file in files:
        category = get_category(file.suffix)
        target_folder = folder / category

        try:
            if target_folder.is_symlink():
                raise OSError("Symbolic link destination not allowed")

            target_folder.mkdir(exist_ok=True)

            destination = unique_destination(
                target_folder / file.name
            )

            shutil.move(str(file), str(destination))

            summary[category] = summary.get(category, 0) + 1
            moved += 1

            print(GREEN + f"Moved: {file.name} --> {category}/"
                  + RESET)

            try:
                write_log(f"Moved {file} to {destination}")
            except OSError:
                print(YELLOW + "Warning: Could not write log." + RESET)

        except OSError as error:
            failed += 1
            print(RED + f"Failed: {file.name} - {error}" + RESET)

    print(CYAN + "\nORGANIZATION SUMMARY" + RESET)
    print("-" * 40)

    for category, count in summary.items():
        print(f"{category:<20}: {count} files")

    print("-" * 40)
    print(GREEN + f"Successfully moved: {moved}" + RESET)
    print(f"Failed: {failed}")


def view_log():
    if not LOG_FILE.exists():
        print(YELLOW + "No activity recorded yet!" + RESET)
        return

    print(CYAN + "\nACTIVITY LOG" + RESET)
    print("-" * 55)
    print(LOG_FILE.read_text(encoding="utf-8"))


heading()

name = input("Enter your name: ").strip() or "User"
print(GREEN + f"\nWelcome, {name}!" + RESET)

while True:
    heading()

    print("1. View File Categories")
    print("2. Preview File Organization")
    print("3. Organize Files")
    print("4. View Activity Log")
    print("5. Exit")

    choice = input("\nEnter your choice: ").strip()

    try:
        if choice == "1":
            for category, extensions in CATEGORIES.items():
                print(f"{category}: {', '.join(extensions)}")
            print("Others: Unrecognized file types")

        elif choice == "2":
            folder = get_folder()
            if folder is not None:
                preview(folder)

        elif choice == "3":
            folder = get_folder()
            if folder is not None:
                organize_files(folder)

        elif choice == "4":
            view_log()

        elif choice == "5":
            print(GREEN + f"Thank you, {name}!" + RESET)
            break

        else:
            print(RED + "Invalid choice! Try again." + RESET)

    except OSError as error:
        print(RED + f"Error: {error}" + RESET)
