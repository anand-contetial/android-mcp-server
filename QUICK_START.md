# Android MCP Server - Quick Start Guide

## ✅ Setup Status: COMPLETE

Your Android MCP Server is fully configured and tested!

---

## What's Ready

1. **✅ All Dependencies Installed**
   - Python 3.11.14 (via uv)
   - All required packages (mcp, pure-python-adb, PyYAML, Pillow)
   - ADB configured and working

2. **✅ Configuration Complete**
   - Auto-device detection enabled
   - Currently connected: emulator-5554 (Android 16)
   - Claude Desktop config created

3. **✅ All Tests Passed**
   - 25/25 unit tests passed
   - 4/4 integration tests passed
   - All 5 MCP tools verified working

---

## How to Use with Claude Desktop

### Step 1: Restart Claude Desktop
Close and reopen Claude Desktop completely to load the new MCP server.

### Step 2: Verify Connection
Look for the 🔌 (plug) icon in Claude Desktop showing MCP servers are connected.

### Step 3: Start Automating!
Ask Claude to interact with your Android device using natural language.

---

## Example Commands to Try

### Take a Screenshot
```
"Take a screenshot of my Android device"
```

### List All Apps
```
"Show me all installed apps on my Android device"
```

### Get Device Information
```
"What's the model and Android version of my device?"
```

### Analyze UI Elements
```
"Get the UI layout and show me clickable elements"
```

### Execute Custom Commands
```
"Execute adb command: dumpsys battery"
```

### Find App Intents
```
"Get all available intents for com.android.settings"
```

---

## Available Tools

| Tool | Description | Example |
|------|-------------|---------|
| `get_packages()` | List all installed packages | "List installed apps" |
| `execute_adb_shell_command(cmd)` | Run any ADB command | "Run adb command: getprop" |
| `get_screenshot()` | Capture device screen | "Take a screenshot" |
| `get_uilayout()` | Get clickable UI elements | "Show clickable buttons" |
| `get_package_action_intents(pkg)` | Get app intents | "Get intents for Chrome" |

---

## Connected Device

**Current Device:** emulator-5554
- **Model:** sdk_gphone64_x86_64
- **Android Version:** 16
- **Packages:** 250 installed
- **Status:** ✅ Connected and working

To see all connected devices, run:
```bash
adb devices
```

---

## Configuration Files

### Server Config
**Location:** `E:\codebase\android-mcp-server\config.yaml`
```yaml
device:
  name: null  # Auto-select when only one device connected
```

### Claude Desktop Config
**Location:** `C:\Users\USER\AppData\Roaming\Claude\claude_desktop_config.json`
```json
{
  "mcpServers": {
    "android": {
      "command": "C:\\Python\\Python310\\Scripts\\uv.exe",
      "args": ["--directory", "E:\\codebase\\android-mcp-server", "run", "server.py"]
    }
  }
}
```

---

## Manual Testing

To manually test the server works:

```bash
cd E:\codebase\android-mcp-server

# Run unit tests
C:\Python\Python310\Scripts\uv.exe run pytest tests/ -v

# Run integration tests
C:\Python\Python310\Scripts\uv.exe run python test_manual.py
```

---

## Troubleshooting

### MCP Server Not Showing in Claude Desktop

1. **Restart Claude Desktop completely**
   - Close all windows
   - Reopen the application

2. **Check device connection**
   ```bash
   adb devices
   ```
   Should show: `emulator-5554    device`

3. **Verify config file**
   - Location: `C:\Users\USER\AppData\Roaming\Claude\claude_desktop_config.json`
   - Should contain the "android" MCP server entry

4. **Check Claude Desktop logs**
   - Look for MCP connection errors
   - Check if server is starting correctly

### No Devices Found

1. **Start your emulator or connect physical device**
2. **Enable USB debugging** (for physical devices)
3. **Run:** `adb devices` to verify connection

### Multiple Devices Connected

Edit `config.yaml` and specify which device:
```yaml
device:
  name: "emulator-5554"  # Replace with your device serial
```

---

## Documentation

- **Setup Guide:** `SETUP_COMPLETE.md`
- **Test Report:** `TEST_REPORT.md`
- **Full Documentation:** `README.md`
- **This Guide:** `QUICK_START.md`

---

## What's Next?

### 🎉 You're Ready!

1. **Restart Claude Desktop**
2. **Try the example commands above**
3. **Explore Android automation through natural language**

### Advanced Usage

- Automate app testing workflows
- Extract data from device
- Debug app issues
- Perform UI testing
- Configure device settings

---

**Setup Date:** 2025-11-04
**Status:** ✅ Production Ready
**Version:** 0.1.0

**Happy Automating! 🤖📱**
