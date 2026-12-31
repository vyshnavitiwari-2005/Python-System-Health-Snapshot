import os
import shutil


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# Function to convert bytes into readable sizes
def human_size(num_bytes):
    size = float(num_bytes)
    units = ("B", "KB", "MB", "GB", "TB", "PB")

    for unit in units:
        if size < 1024 or unit == "PB":
            return f"{size:.1f} {unit}"

        size /= 1024


# Function to resolve folder paths
def resolve_path(path):
    expanded = os.path.expandvars(os.path.expanduser(str(path)))

    if not os.path.isabs(expanded):
        expanded = os.path.join(BASE_DIR, expanded)

    return os.path.abspath(expanded)


# Base class for all monitoring checks
class Check:

    registry = {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        Check.registry[cls.__name__] = cls

    def __init__(self, config, check_settings):
        self.config = config
        self.check_settings = check_settings

        self.name = check_settings.get(
            "name",
            self.__class__.__name__
        )

    # Common result format for every check
    def make_result(self, status, detail):
        return {
            "name": self.name,
            "status": status,
            "detail": str(detail)
        }

    def run(self):
        raise NotImplementedError(
            "Each check must implement its own run() method."
        )


# Class to check disk space
class DiskSpaceCheck(Check):

    def run(self):

        try:
            disk_path = resolve_path(
                self.config.get("disk_path", ".")
            )

            disk = shutil.disk_usage(disk_path)

            if disk.total == 0:
                return self.make_result(
                    "FAIL",
                    "Disk total space is zero."
                )

            free_percent = (disk.free / disk.total) * 100

            thresholds = self.config["thresholds"]

            warn_limit = float(
                thresholds["min_free_percent"]
            )

            fail_limit = float(
                thresholds["fail_free_percent"]
            )

            total_gb = disk.total / (1024 ** 3)
            used_gb = disk.used / (1024 ** 3)
            free_gb = disk.free / (1024 ** 3)

            detail = (
                f"Total: {total_gb:.2f} GB | "
                f"Used: {used_gb:.2f} GB | "
                f"Free: {free_gb:.2f} GB "
                f"({free_percent:.1f}%)"
            )

            if free_percent < fail_limit:
                return self.make_result("FAIL", detail)

            if free_percent < warn_limit:
                return self.make_result("WARN", detail)

            return self.make_result("OK", detail)

        except (OSError, KeyError, TypeError, ValueError) as error:
            return self.make_result(
                "FAIL",
                f"Disk check could not run: {error}"
            )


# Class to calculate folder sizes
class FolderSizeCheck(Check):

    def run(self):

        folders = self.config.get(
            "folders_to_watch",
            []
        )

        if not folders:
            return self.make_result(
                "WARN",
                "No folders are configured to watch."
            )

        thresholds = self.config["thresholds"]

        warn_limit = float(
            thresholds["max_folder_mb"]
        )

        fail_limit = float(
            thresholds["fail_folder_mb"]
        )

        overall_status = "OK"
        details = []
        found_folder = False

        for configured_folder in folders:

            folder = resolve_path(configured_folder)

            if not os.path.isdir(folder):

                details.append(
                    f"{folder}: folder not found"
                )

                if overall_status == "OK":
                    overall_status = "WARN"

                continue

            found_folder = True
            total_bytes = 0

            def ignore_walk_error(_error):
                return None

            for current_folder, subfolders, filenames in os.walk(
                folder,
                onerror=ignore_walk_error
            ):

                for filename in filenames:

                    file_path = os.path.join(
                        current_folder,
                        filename
                    )

                    try:
                        total_bytes += os.path.getsize(file_path)

                    except OSError:
                        continue

            size_mb = total_bytes / (1024 ** 2)

            details.append(
                f"{folder}: {human_size(total_bytes)}"
            )

            if size_mb > fail_limit:
                overall_status = "FAIL"

            elif size_mb > warn_limit and overall_status == "OK":
                overall_status = "WARN"

        if not found_folder:
            overall_status = "WARN"

        return self.make_result(
            overall_status,
            " | ".join(details)
        )


# Class to find the largest files
class LargeFileCheck(Check):

    def run(self):

        folders = self.config.get(
            "folders_to_watch",
            []
        )

        valid_folders = [
            resolve_path(folder)
            for folder in folders
            if os.path.isdir(resolve_path(folder))
        ]

        if not valid_folders:
            return self.make_result(
                "WARN",
                "No valid folders are available to scan."
            )

        all_files = []

        def ignore_walk_error(_error):
            return None

        for folder in valid_folders:

            for current_folder, subfolders, filenames in os.walk(
                folder,
                onerror=ignore_walk_error
            ):

                for filename in filenames:

                    file_path = os.path.join(
                        current_folder,
                        filename
                    )

                    try:
                        file_size = os.path.getsize(file_path)

                        all_files.append(
                            (file_size, file_path)
                        )

                    except OSError:
                        continue

        if not all_files:
            return self.make_result(
                "WARN",
                "No readable files were found."
            )

        # Sort files from largest to smallest
        all_files.sort(
            key=lambda item: item[0],
            reverse=True
        )

        number_to_show = int(
            self.config.get("largest_files_count", 5)
        )

        largest_files = all_files[:number_to_show]

        biggest_mb = largest_files[0][0] / (1024 ** 2)

        thresholds = self.config["thresholds"]

        warn_limit = float(
            thresholds["max_file_mb"]
        )

        fail_limit = float(
            thresholds["fail_file_mb"]
        )

        file_details = [
            f"{os.path.basename(file_path)} "
            f"({human_size(file_size)})"
            for file_size, file_path in largest_files
        ]

        detail = "Top files: " + ", ".join(file_details)

        if biggest_mb > fail_limit:
            return self.make_result("FAIL", detail)

        if biggest_mb > warn_limit:
            return self.make_result("WARN", detail)

        return self.make_result("OK", detail)