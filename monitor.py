
import os
import shutil
import datetime

# Function to calculate folder size

def get_folder_size(folder_path):

    total_size = 0

    for current_folder, subfolders, filenames in os.walk(folder_path):

        for filename in filenames:

            file_path = os.path.join(current_folder, filename)

            try:
                total_size += os.path.getsize(file_path)

            except OSError:
                continue

    return total_size

# Function to find the largest files

def get_largest_files(folders_to_check, limit=5):

    largest_files = []

    for folder_name in folders_to_check:

        folder_path = os.path.join(os.path.expanduser("~"), folder_name)

        if os.path.isdir(folder_path):

            for current_folder, subfolders, filenames in os.walk(folder_path):

                for filename in filenames:

                    file_path = os.path.join(current_folder, filename)

                    try:
                        file_size = os.path.getsize(file_path)
                        largest_files.append((file_size, file_path))

                    except OSError:
                        continue

    largest_files.sort(reverse=True)

    return largest_files[:limit]
#####

print("SYSTEM HEALTH SNAPSHOT")
print("Python project started successfully!")
# Function to check disk usage
def get_disk_usage(path):
    disk = shutil.disk_usage(path)

    total_gb = disk.total / (1024 ** 3)
    used_gb = disk.used / (1024 ** 3)
    free_gb = disk.free / (1024 ** 3)
    free_percent = (disk.free / disk.total) * 100

    return total_gb, used_gb, free_gb, free_percent
# Function to convert bytes into readable units
def human_size(num_bytes):
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if num_bytes < 1024:
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024
# Step 1: Check disk space

total_gb, used_gb, free_gb, free_percent = get_disk_usage("C:\\")

print("\nDISK SPACE INFORMATION")

print(f"Total disk space: {total_gb:.2f} GB")
print(f"Used disk space: {used_gb:.2f} GB")
print(f"Free disk space: {free_gb:.2f} GB")
print(f"Free disk percentage: {free_percent:.2f}%")
# Step 2: Check folder sizes

folder_input = input("Enter folder path (press Enter for current folder): ").strip()

if folder_input:
    scan_folder = os.path.expanduser(folder_input)
    if not os.path.isabs(scan_folder):
        scan_folder = os.path.join(os.path.expanduser("~"), scan_folder)
else:
    scan_folder = os.getcwd()

folders_to_check = [scan_folder]

print("\nFOLDER SIZE INFORMATION")
total_folder_size = 0
for folder_name in folders_to_check:

    folder_path = os.path.join(os.path.expanduser("~"), folder_name)

    if os.path.isdir(folder_path):

        total_size = get_folder_size(folder_path)
        total_folder_size += total_size
        size_gb = total_size / (1024 ** 3)

        print(f"{folder_name}: {size_gb:.2f} GB")

    else:
        print(f"{folder_name}: Folder not found")
# Save one summary line for every run
summary_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

with open("health_log.txt", "a", encoding="utf-8") as log_file:
    log_file.write(
        f"{summary_time} | Free disk: {free_percent:.2f}% | "
        f"Folder size: {human_size(total_folder_size)}\n"
    )
        # Step 3: Find the largest files

# Step 3: Find the largest files

largest_files = get_largest_files(folders_to_check)

print("\nLARGEST FILES")

if largest_files:

    for file_size, file_path in largest_files:

        print(f"{os.path.basename(file_path)} - {human_size(file_size)}")
else:
    print("No files found in the selected folders.")

# Step 4: Get current date and time

current_time = datetime.datetime.now()

formatted_time = current_time.strftime("%d-%m-%Y %H:%M:%S")

print("\nREPORT DATE AND TIME")

print(f"Report generated on: {formatted_time}")


# Step 5: Save the report into a log file

report_lines = []

report_lines.append("\n" + "=" * 50)
report_lines.append("SYSTEM HEALTH SNAPSHOT")
report_lines.append(f"Report generated on: {formatted_time}")

report_lines.append("\nDISK SPACE INFORMATION")
report_lines.append(f"Total disk space: {total_gb:.2f} GB")
report_lines.append(f"Used disk space: {used_gb:.2f} GB")
report_lines.append(f"Free disk space: {free_gb:.2f} GB")

report_lines.append("\nFOLDER SIZE INFORMATION")

for folder_name in folders_to_check:

    folder_path = os.path.join(os.path.expanduser("~"), folder_name)

    if os.path.isdir(folder_path):

        folder_size = get_folder_size(folder_path)
        size_gb = folder_size / (1024 ** 3)

        report_lines.append(f"{folder_name}: {size_gb:.2f} GB")

    else:
        report_lines.append(f"{folder_name}: Folder not found")

report_lines.append("\nLARGEST FILES")

for file_size, file_path in largest_files:

    size_mb = file_size / (1024 ** 2)

    report_lines.append(f"{os.path.basename(file_path)} - {size_mb:.2f} MB")

with open("system_health.log", "a", encoding="utf-8") as log_file:

    log_file.write("\n".join(report_lines) + "\n")

print("\nReport saved successfully to system_health.log")




