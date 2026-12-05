"""Show the existing Tinkerbean emulator window when its launcher is clicked."""
import os

from android_device import AVD_NAME


def show_phone_window():
    if os.name != 'nt':
        return False
    import ctypes
    from ctypes import wintypes

    user = ctypes.WinDLL('user32', use_last_error=True)
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    user.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    user.FindWindowW.restype = wintypes.HWND
    user.GetForegroundWindow.restype = wintypes.HWND
    user.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user.GetWindowThreadProcessId.restype = wintypes.DWORD
    user.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
    user.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user.BringWindowToTop.argtypes = [wintypes.HWND]
    user.SetForegroundWindow.argtypes = [wintypes.HWND]
    kernel.GetCurrentThreadId.restype = wintypes.DWORD
    window = user.FindWindowW(None, 'Android Emulator - ' + AVD_NAME + ':5580')
    if not window:
        return False
    foreground = user.GetForegroundWindow()
    current_thread = kernel.GetCurrentThreadId()
    foreground_thread = user.GetWindowThreadProcessId(foreground, None) if foreground else 0
    attached = False
    try:
        # Explorer may have launched us while another app still owns the keyboard focus.
        if foreground_thread and foreground_thread != current_thread:
            attached = bool(user.AttachThreadInput(current_thread, foreground_thread, True))
        user.ShowWindow(window, 9)  # Restore a minimized phone, preserving its size and position.
        user.BringWindowToTop(window)
        user.SetForegroundWindow(window)
        return user.GetForegroundWindow() == window
    finally:
        if attached:
            user.AttachThreadInput(current_thread, foreground_thread, False)
