import ctypes
from ctypes import wintypes

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

LRESULT = ctypes.c_ssize_t
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
HANDLER_ROUTINE = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.DWORD)

user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.DefWindowProcW.restype = LRESULT
kernel32.SetConsoleCtrlHandler.argtypes = [HANDLER_ROUTINE, wintypes.BOOL]
kernel32.SetConsoleCtrlHandler.restype = wintypes.BOOL

WS_OVERLAPPEDWINDOW, CW_USEDEFAULT = 0x00CF0000, 0x80000000
WM_DESTROY, WM_MOVE, WM_SIZE, WM_CLOSE = 0x0002, 0x0003, 0x0005, 0x0010
WM_ERASEBKGND, WM_HOTKEY = 0x0014, 0x0312

HK_CAPTURE, HK_TOGGLE, HK_EXIT = 1, 2, 3
MOD_ALT, MOD_CONTROL, MOD_NOREPEAT = 0x0001, 0x0002, 0x4000
VK_F11 = 0x7A

class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT), ("style", wintypes.UINT),
        ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int), ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HANDLE), ("hCursor", wintypes.HANDLE),
        ("hbrBackground", wintypes.HBRUSH), ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR), ("hIconSm", wintypes.HANDLE),
    ]


class ContainerHostWindow:
    """Native 64-bit safe Win32 host window acting as the composite frame."""

    def __init__(self, on_capture, on_toggle, on_geometry_change, on_exit):
        self.on_capture = on_capture
        self.on_toggle = on_toggle
        self.on_geometry_change = on_geometry_change
        self.on_exit = on_exit
        self.hwnd = None
        self._wnd_proc_ref = WNDPROC(self._wnd_proc)
        self._ctrl_handler_ref = HANDLER_ROUTINE(self._on_console_ctrl)
        kernel32.SetConsoleCtrlHandler(self._ctrl_handler_ref, True)
        self._create_window()
        self._register_hotkeys()

    def _on_console_ctrl(self, ctrl_type):
        self.on_exit()
        return False

    def _create_window(self):
        hinst = kernel32.GetModuleHandleW(None)
        class_name = "HCC_HostFrameClass"
        wc = WNDCLASSEXW(cbSize=ctypes.sizeof(WNDCLASSEXW), lpfnWndProc=self._wnd_proc_ref, hInstance=hinst, hbrBackground=None, lpszClassName=class_name)
        user32.RegisterClassExW(ctypes.byref(wc))
        self.hwnd = user32.CreateWindowExW(0, class_name, "Heterogeneous Window Containers", WS_OVERLAPPEDWINDOW, CW_USEDEFAULT, CW_USEDEFAULT, 1024, 720, None, None, hinst, None)

    def _register_hotkeys(self):
        user32.RegisterHotKey(None, HK_CAPTURE, MOD_NOREPEAT, VK_F11)
        user32.RegisterHotKey(None, HK_TOGGLE, MOD_ALT | MOD_NOREPEAT, VK_F11)
        user32.RegisterHotKey(None, HK_EXIT, MOD_CONTROL | MOD_NOREPEAT, VK_F11)

    def _unregister_hotkeys(self):
        for hk in (HK_CAPTURE, HK_TOGGLE, HK_EXIT):
            user32.UnregisterHotKey(None, hk)

    def show_frame(self):
        user32.ShowWindow(self.hwnd, 5)
        user32.UpdateWindow(self.hwnd)

    def set_title(self, text: str):
        if self.hwnd:
            user32.SetWindowTextW(self.hwnd, text)

    def _wnd_proc(self, hwnd, msg, wparam, lparam):
        if msg == WM_ERASEBKGND:
            return 1
        if msg in (WM_MOVE, WM_SIZE):
            self.on_geometry_change()
        elif msg in (WM_CLOSE, WM_DESTROY):
            self._unregister_hotkeys()
            self.on_exit()
            user32.PostQuitMessage(0)
            return 0
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def run_loop(self):
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
            if msg.message == WM_HOTKEY:
                if msg.wParam == HK_CAPTURE:
                    self.on_capture()
                elif msg.wParam == HK_TOGGLE:
                    self.on_toggle()
                elif msg.wParam == HK_EXIT:
                    self._unregister_hotkeys()
                    self.on_exit()
                    user32.PostQuitMessage(0)
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
