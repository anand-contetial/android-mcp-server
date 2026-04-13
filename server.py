import glob
import os
import sys

import yaml
from mcp.server.fastmcp import FastMCP, Image

from adbdevicemanager import AdbDeviceManager

# Track screenshots saved during this session for cleanup
_saved_screenshots: list[str] = []

CONFIG_FILE = "config.yaml"
CONFIG_FILE_EXAMPLE = "config.yaml.example"

# Load config (make config file optional)
config = {}
device_name = None
adb_path = "adb"
temp_dir = "."

if os.path.exists(CONFIG_FILE):
    try:
        with open(CONFIG_FILE) as f:
            config = yaml.safe_load(f.read()) or {}
        device_config = config.get("device", {})
        configured_device_name = device_config.get(
            "name") if device_config else None

        # Support multiple ways to specify auto-selection:
        # 1. name: null (None in Python)
        # 2. name: "" (empty string)
        # 3. name field completely missing
        if configured_device_name and configured_device_name.strip():
            device_name = configured_device_name.strip()
            print(f"Loaded config from {CONFIG_FILE}")
            print(f"Configured device: {device_name}")
        else:
            print(f"Loaded config from {CONFIG_FILE}")
            print(
                "No device specified in config, will auto-select if only one device connected")

        adb_config = config.get("adb", {})
        if adb_config and adb_config.get("path"):
            adb_path = adb_config["path"]
            print(f"Using adb: {adb_path}")

        configured_temp_dir = config.get("temp_dir")
        if configured_temp_dir:
            temp_dir = configured_temp_dir
            os.makedirs(temp_dir, exist_ok=True)
            print(f"Using temp dir: {temp_dir}")

    except Exception as e:
        print(f"Error loading config file {CONFIG_FILE}: {e}", file=sys.stderr)
        print(
            f"Please check the format of your config file or recreate it from {CONFIG_FILE_EXAMPLE}", file=sys.stderr)
        sys.exit(1)
else:
    print(
        f"Config file {CONFIG_FILE} not found, using auto-selection for device")

# Initialize MCP and device manager
# AdbDeviceManager will handle auto-selection if device_name is None
mcp = FastMCP("android")
deviceManager = AdbDeviceManager(device_name, adb_path=adb_path, temp_dir=temp_dir)


@mcp.tool()
def get_packages() -> str:
    """
    Get all installed packages on the device
    Returns:
        str: A list of all installed packages on the device as a string
    """
    result = deviceManager.get_packages()
    return result


@mcp.tool()
def execute_adb_shell_command(command: str) -> str:
    """Executes an ADB command and returns the output or an error.
    Args:
        command (str): The ADB shell command to execute
    Returns:
        str: The output of the ADB command
    """
    result = deviceManager.execute_adb_shell_command(command)
    return result


@mcp.tool()
def get_uilayout() -> str:
    """
    Retrieves information about clickable elements in the current UI.
    Returns a formatted string containing details about each clickable element,
    including its text, content description, bounds, and center coordinates.

    Returns:
        str: A formatted list of clickable elements with their properties
    """
    result = deviceManager.get_uilayout()
    return result


@mcp.tool()
def get_screenshot() -> Image:
    """Takes a screenshot of the device and returns it as an image in the conversation.
    WARNING: For bulk screenshot capture, use save_screenshot instead to avoid
    hitting Claude's many-image dimension limit.
    Returns:
        Image: the screenshot
    """
    path = deviceManager.take_screenshot()
    return Image(path=path)


@mcp.tool()
def save_screenshot(file_path: str) -> str:
    """Takes a screenshot and saves it to the specified file path WITHOUT returning
    the image in the conversation. Use this for bulk screenshot capture to avoid
    Claude's many-image context limit error.
    Args:
        file_path (str): Full path where the screenshot should be saved (e.g. ./TEMP/home_screen.png)
    Returns:
        str: Confirmation message with the saved file path and dimensions
    """
    from PIL import Image as PILImg
    # Ensure parent directory exists
    parent_dir = os.path.dirname(file_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    path = deviceManager.take_screenshot(save_path=file_path)
    _saved_screenshots.append(os.path.abspath(path))
    # Return text metadata only — no image in context
    with PILImg.open(path) as img:
        w, h = img.size
    return f"Screenshot saved: {path} ({w}x{h}px) | Total saved this session: {len(_saved_screenshots)}"


@mcp.tool()
def view_saved_screenshot(file_path: str) -> Image:
    """Returns a previously saved screenshot as an image in the conversation.
    Use this to selectively view specific screenshots saved by save_screenshot.
    Args:
        file_path (str): Path to the saved screenshot file
    Returns:
        Image: the screenshot image
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Screenshot not found: {file_path}")
    return Image(path=file_path)


@mcp.tool()
def cleanup_screenshots(path: str = "", delete_all_session: bool = False) -> str:
    """Deletes saved screenshots to free disk space.

    Three modes:
    1. Single file:        cleanup_screenshots(path="./TEMP/farmer/home.png")
    2. Directory (glob):   cleanup_screenshots(path="./TEMP/farmer/")  — deletes all .png files in that dir
    3. All session files:  cleanup_screenshots(delete_all_session=True) — deletes every screenshot saved this session

    Args:
        path: File path or directory to clean up. If directory, deletes all .png files in it.
        delete_all_session: If True, deletes all screenshots saved during this MCP session.
    Returns:
        str: Summary of deleted files and freed space
    """
    deleted = 0
    freed_bytes = 0
    errors = []

    files_to_delete: list[str] = []

    if delete_all_session:
        files_to_delete = list(_saved_screenshots)
    elif path:
        abs_path = os.path.abspath(path)
        if os.path.isfile(abs_path):
            files_to_delete = [abs_path]
        elif os.path.isdir(abs_path):
            files_to_delete = glob.glob(os.path.join(abs_path, "**", "*.png"), recursive=True)
        else:
            return f"Path not found: {path}"
    else:
        return "Provide a path or set delete_all_session=True"

    for f in files_to_delete:
        try:
            if os.path.exists(f):
                freed_bytes += os.path.getsize(f)
                os.remove(f)
                deleted += 1
                # Remove from session tracking
                if f in _saved_screenshots:
                    _saved_screenshots.remove(f)
        except OSError as e:
            errors.append(f"{f}: {e}")

    freed_mb = freed_bytes / (1024 * 1024)
    result = f"Deleted {deleted} file(s), freed {freed_mb:.1f} MB"
    if errors:
        result += f" | {len(errors)} error(s): {'; '.join(errors[:3])}"
    result += f" | Remaining tracked: {len(_saved_screenshots)}"
    return result


@mcp.tool()
def list_saved_screenshots() -> str:
    """Lists all screenshots saved during this session with file sizes.
    Returns:
        str: List of saved screenshot paths and their sizes
    """
    if not _saved_screenshots:
        return "No screenshots saved this session."

    lines = []
    total_bytes = 0
    for f in _saved_screenshots:
        if os.path.exists(f):
            size = os.path.getsize(f)
            total_bytes += size
            lines.append(f"  {f} ({size / 1024:.0f} KB)")
        else:
            lines.append(f"  {f} (MISSING)")

    total_mb = total_bytes / (1024 * 1024)
    lines.insert(0, f"Saved screenshots: {len(_saved_screenshots)} ({total_mb:.1f} MB total)")
    return "\n".join(lines)


@mcp.tool()
def get_package_action_intents(package_name: str) -> list[str]:
    """
    Get all non-data actions from Activity Resolver Table for a package
    Args:
        package_name (str): The name of the package to get actions for
    Returns:
        list[str]: A list of all non-data actions from the Activity Resolver Table for the package
    """
    result = deviceManager.get_package_action_intents(package_name)
    return result


if __name__ == "__main__":
    mcp.run(transport="stdio")
