# Android MCP Server

An MCP (Model Context Protocol) server that provides programmatic control over
Android devices through ADB (Android Debug Bridge). This server exposes
various Android device management capabilities that can be accessed by MCP
clients like [Claude desktop](https://modelcontextprotocol.io/quickstart/user)
and Code editors
(e.g. [Cursor](https://docs.cursor.com/context/model-context-protocol))

## Features

- 🔧 ADB Command Execution
- 📸 Device Screenshot Capture (with bulk save/view/cleanup support)
- 🎯 UI Layout Analysis
- 📱 Device Package Management
- 🗂️ Screenshot Session Management (save, list, view, cleanup)

## Prerequisites

- Python 3.x
- ADB (Android Debug Bridge) installed and configured
- Android device or emulator (not tested)

## Installation

1. Clone the repository:

```bash
git clone https://github.com/minhalvp/android-mcp-server.git
cd android-mcp-server
```

2. Install dependencies:
This project uses [uv](https://github.com/astral-sh/uv) for project
management via various methods of
[installation](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv python install 3.11
uv sync
```

## Configuration

The server supports flexible device configuration with multiple usage scenarios.

### Device Selection Modes

**1. Automatic Selection (Recommended for single device)**

- No configuration file needed
- Automatically connects to the only connected device
- Perfect for development with a single test device

**2. Manual Device Selection**

- Use when you have multiple devices connected
- Specify exact device in configuration file

### Configuration File (Optional)

The configuration file (`config.yaml`) is **optional**. If not present, the server will automatically select the device if only one is connected.

#### For Automatic Selection

Simply ensure only one device is connected and run the server - no configuration needed!

#### For Manual Selection

1. Create a configuration file:

```bash
cp config.yaml.example config.yaml
```

2. Edit `config.yaml` and specify your device:

```yaml
device:
  name: "your-device-serial-here" # Device identifier from 'adb devices'
```

**For auto-selection**, you can use any of these methods:

```yaml
device:
  name: null              # Explicit null (recommended)
  # name: ""              # Empty string
  # name:                 # Or leave empty/comment out
```

#### Custom ADB Path

If `adb` is not in your system PATH, you can specify its location:

```yaml
adb:
  path: "/usr/local/bin/adb"  # Full path to your adb binary
```

#### Custom Temp Directory

By default, temporary files (screenshots, UI dumps) are stored in the project root. You can configure a custom directory:

```yaml
temp_dir: "./TEMP"  # Directory for temporary files (created automatically)
```

### Finding Your Device Serial

To find your device identifier, run:

```bash
adb devices
```

Example output:

```
List of devices attached
13b22d7f        device
emulator-5554   device
```

Use the first column value (e.g., `13b22d7f` or `emulator-5554`) as the device name.

### Usage Scenarios

| Scenario | Configuration Required | Behavior |
|----------|----------------------|----------|
| Single device connected | None | ✅ Auto-connects to the device |
| Multiple devices, want specific one | `config.yaml` with `device.name` | ✅ Connects to specified device |
| Multiple devices, no config | None | ❌ Shows error with available devices |
| No devices connected | N/A | ❌ Shows "no devices" error |

**Note**: If you have multiple devices connected and don't specify which one to use, the server will show an error message listing all available devices.

## Usage

An MCP client is needed to use this server. The Claude Desktop app is an example
of an MCP client. To use this server with Claude Desktop:

1. Locate your Claude Desktop configuration file:

   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`

2. Add the Android MCP server configuration to the `mcpServers` section:

```json
{
  "mcpServers": {
    "android": {
      "command": "path/to/uv",
      "args": ["--directory", "path/to/android-mcp-server", "run", "server.py"]
    }
  }
}
```

Replace:

- `path/to/uv` with the actual path to your `uv` executable
- `path/to/android-mcp-server` with the absolute path to where you cloned this
repository

<https://github.com/user-attachments/assets/c45bbc17-f698-43e7-85b4-f1b39b8326a8>

### Available Tools

The server exposes the following tools:

```python
def get_packages() -> str:
    """
    Get all installed packages on the device.
    Returns:
        str: A list of all installed packages on the device as a string
    """
```

```python
def execute_adb_command(command: str) -> str:
    """
    Executes an ADB command and returns the output.
    Args:
        command (str): The ADB command to execute
    Returns:
        str: The output of the ADB command
    """
```

```python
def get_uilayout() -> str:
    """
    Retrieves information about clickable elements in the current UI.
    Returns a formatted string containing details about each clickable element,
    including their text, content description, bounds, and center coordinates.

    Returns:
        str: A formatted list of clickable elements with their properties
    """
```

```python
def get_screenshot() -> Image:
    """
    Takes a screenshot of the device and returns it as an image in the conversation.
    WARNING: For bulk screenshot capture, use save_screenshot instead to avoid
    hitting Claude's many-image dimension limit.
    Returns:
        Image: the screenshot
    """
```

```python
def save_screenshot(file_path: str) -> str:
    """
    Takes a screenshot and saves it to the specified file path WITHOUT returning
    the image in the conversation. Use this for bulk screenshot capture to avoid
    Claude's many-image context limit error.
    Args:
        file_path (str): Full path where the screenshot should be saved
    Returns:
        str: Confirmation message with the saved file path and dimensions
    """
```

```python
def view_saved_screenshot(file_path: str) -> Image:
    """
    Returns a previously saved screenshot as an image in the conversation.
    Use this to selectively view specific screenshots saved by save_screenshot.
    Args:
        file_path (str): Path to the saved screenshot file
    Returns:
        Image: the screenshot image
    """
```

```python
def list_saved_screenshots() -> str:
    """
    Lists all screenshots saved during this session with file sizes.
    Returns:
        str: List of saved screenshot paths and their sizes
    """
```

```python
def cleanup_screenshots(path: str = "", delete_all_session: bool = False) -> str:
    """
    Deletes saved screenshots to free disk space.
    Three modes:
    1. Single file:        cleanup_screenshots(path="./TEMP/home.png")
    2. Directory (glob):   cleanup_screenshots(path="./TEMP/farmer/")
    3. All session files:  cleanup_screenshots(delete_all_session=True)
    Returns:
        str: Summary of deleted files and freed space
    """
```

```python
def get_package_action_intents(package_name: str) -> list[str]:
    """
    Get all non-data actions from Activity Resolver Table for a package
    Args:
        package_name (str): The name of the package to get actions for
    Returns:
        list[str]: A list of all non-data actions from the Activity Resolver
        Table for the package
    """
```

## Known Issue Fix: Claude Image Dimension Limit

When using `get_screenshot` repeatedly during a session, Claude may throw the following error:

> An image in the conversation exceeds the dimension limit for many-image requests (2000px). Run `/compact` to remove old images from context, or start a new session.

This happens because Claude enforces a **2000px dimension cap** when multiple images are present in the conversation context. Android device screenshots often exceed this limit.

### How This Is Fixed

1. **Automatic downscaling** — Screenshots are now scaled down by 70% and then capped to a **max dimension of 800px** (configurable), ensuring they always stay well under Claude's 2000px limit, even with many images in context.

2. **Save-without-displaying workflow** — For bulk screenshot capture (e.g., documenting multiple screens), use `save_screenshot` instead of `get_screenshot`. This saves the screenshot to disk **without injecting the image into the conversation**, completely avoiding the dimension limit. You can then selectively view specific screenshots with `view_saved_screenshot`.

3. **Session cleanup** — Use `list_saved_screenshots` and `cleanup_screenshots` to manage disk space after bulk captures.

### Recommended Workflow for Multiple Screenshots

```
# Save screenshots to disk (no image in context)
save_screenshot("./TEMP/screen1.png")
save_screenshot("./TEMP/screen2.png")
save_screenshot("./TEMP/screen3.png")

# View only the ones you need
view_saved_screenshot("./TEMP/screen2.png")

# Clean up when done
cleanup_screenshots(delete_all_session=True)
```

## Contributing

Contributions are welcome!

## Acknowledgments

- Built with
[Model Context Protocol (MCP)](https://modelcontextprotocol.io/introduction)
