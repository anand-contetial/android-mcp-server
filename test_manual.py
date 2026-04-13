#!/usr/bin/env python3
"""
Manual test script for Android MCP Server
Tests the actual device connection and MCP tools
"""

import sys
from adbdevicemanager import AdbDeviceManager

def test_device_connection():
    """Test device connection and initialization"""
    print("=" * 60)
    print("Testing Device Connection")
    print("=" * 60)
    
    try:
        manager = AdbDeviceManager()
        print("[PASS] Device manager initialized successfully")
        return manager
    except Exception as e:
        print(f"[FAIL] Failed to initialize device manager: {e}")
        sys.exit(1)

def test_get_packages(manager):
    """Test getting installed packages"""
    print("\n" + "=" * 60)
    print("Testing get_packages()")
    print("=" * 60)
    
    try:
        packages = manager.get_packages()
        package_list = packages.split('\n')
        print(f"[PASS] Found {len(package_list)} packages")
        print(f"First 5 packages:")
        for pkg in package_list[:5]:
            print(f"  - {pkg}")
        return True
    except Exception as e:
        print(f"[FAIL] Failed to get packages: {e}")
        return False

def test_adb_command(manager):
    """Test executing ADB shell command"""
    print("\n" + "=" * 60)
    print("Testing execute_adb_shell_command()")
    print("=" * 60)
    
    try:
        result = manager.execute_adb_shell_command("getprop ro.product.model")
        print(f"[PASS] Device model: {result.strip()}")
        
        result = manager.execute_adb_shell_command("getprop ro.build.version.release")
        print(f"[PASS] Android version: {result.strip()}")
        return True
    except Exception as e:
        print(f"[FAIL] Failed to execute ADB command: {e}")
        return False

def test_screenshot(manager):
    """Test taking a screenshot"""
    print("\n" + "=" * 60)
    print("Testing take_screenshot()")
    print("=" * 60)
    
    try:
        manager.take_screenshot()
        import os
        if os.path.exists("compressed_screenshot.png"):
            size = os.path.getsize("compressed_screenshot.png")
            print(f"[PASS] Screenshot saved (size: {size} bytes)")
            return True
        else:
            print("[FAIL] Screenshot file not created")
            return False
    except Exception as e:
        print(f"[FAIL] Failed to take screenshot: {e}")
        return False

def test_ui_layout(manager):
    """Test getting UI layout"""
    print("\n" + "=" * 60)
    print("Testing get_uilayout()")
    print("=" * 60)
    
    try:
        layout = manager.get_uilayout()
        if "No clickable elements" in layout:
            print("WARNING: No clickable elements found (screen might be locked)")
        else:
            elements = layout.split("\n\n")
            print(f"[PASS] Found {len(elements)} clickable elements")
            if elements:
                print(f"First element:")
                print(elements[0])
        return True
    except Exception as e:
        print(f"[FAIL] Failed to get UI layout: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "Android MCP Server - Manual Tests")
    print("=" * 60)
    
    # Test device connection
    manager = test_device_connection()
    
    # Run all tool tests
    results = []
    results.append(("get_packages", test_get_packages(manager)))
    results.append(("execute_adb_command", test_adb_command(manager)))
    results.append(("take_screenshot", test_screenshot(manager)))
    results.append(("get_ui_layout", test_ui_layout(manager)))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\nAll tests passed! MCP server is ready to use.")
        return 0
    else:
        print("\nSome tests failed. Check the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
