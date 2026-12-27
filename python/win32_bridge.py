import ctypes
from ctypes import wintypes

user32 = ctypes.windll.user32

GWL_STYLE = -16
GWLP_HWNDPARENT = -8
WS_CAPTION, WS_THICKFRAME = 0x00C00000, 0x00040000
WS_MINIMIZEBOX, WS_MAXIMIZEBOX, WS_SYSMENU = 0x00020000, 0x00010000, 0x00080000
FRAME_MASK = WS_CAPTION | WS_THICKFRAME | WS_MINIMIZEBOX | WS_MAXIMIZEBOX | WS_SYSMENU

SW_HIDE, SW_SHOW, SW_RESTORE = 0, 5, 9
SWP_NOSIZE, SWP_NOMOVE, SWP_NOZORDER = 0x0001, 0x0002, 0x0004
SWP_NOACTIVATE, SWP_FRAMECHANGED = 0x0010, 0x0020
HWND_TOP = 0

user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.GetWindowLongW.restype = ctypes.c_long
user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
user32.SetWindowLongW.restype = ctypes.c_long
user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
user32.SetWindowLongPtrW.restype = ctypes.c_ssize_t
user32.GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
user32.SetWindowPos.argtypes = [
    wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT
]


class ManagedWindow:
    """Represents an external application window managed by the container."""

    def __init__(self, hwnd: int):
        self.hwnd = hwnd
        self.orig_style = user32.GetWindowLongW(hwnd, GWL_STYLE)
        self.orig_owner = user32.GetWindowLongPtrW(hwnd, GWLP_HWNDPARENT)
        self.orig_rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(self.orig_rect))
        self.title = get_window_title(hwnd)

    def strip_borders(self, owner_hwnd: int = 0):
        if not user32.IsWindow(self.hwnd):
            return
        user32.ShowWindow(self.hwnd, SW_RESTORE)
        user32.SetWindowLongW(self.hwnd, GWL_STYLE, self.orig_style & ~FRAME_MASK)
        if owner_hwnd:
            user32.SetWindowLongPtrW(self.hwnd, GWLP_HWNDPARENT, owner_hwnd)
        flags = SWP_FRAMECHANGED | SWP_NOZORDER | SWP_NOACTIVATE | SWP_NOMOVE | SWP_NOSIZE
        user32.SetWindowPos(self.hwnd, None, 0, 0, 0, 0, flags)

    def restore_state(self):
        if not user32.IsWindow(self.hwnd):
            return
        user32.SetWindowLongPtrW(self.hwnd, GWLP_HWNDPARENT, self.orig_owner)
        user32.SetWindowLongW(self.hwnd, GWL_STYLE, self.orig_style)
        user32.ShowWindow(self.hwnd, SW_SHOW)
        w = self.orig_rect.right - self.orig_rect.left
        h = self.orig_rect.bottom - self.orig_rect.top
        user32.SetWindowPos(self.hwnd, HWND_TOP, self.orig_rect.left, self.orig_rect.top, w, h, SWP_FRAMECHANGED)

    def sync_to_rect(self, x: int, y: int, width: int, height: int, activate: bool = False):
        if not user32.IsWindow(self.hwnd):
            return
        flags = 0 if activate else (SWP_NOACTIVATE | SWP_NOZORDER)
        user32.SetWindowPos(self.hwnd, HWND_TOP, x, y, width, height, flags)

    def set_visible(self, visible: bool):
        if not user32.IsWindow(self.hwnd):
            return
        user32.ShowWindow(self.hwnd, SW_SHOW if visible else SW_HIDE)
        if visible:
            user32.SetForegroundWindow(self.hwnd)


GA_ROOT = 2
user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
user32.GetAncestor.restype = wintypes.HWND


def get_foreground_hwnd() -> int:
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return 0
    root = user32.GetAncestor(hwnd, GA_ROOT)
    return root if root else hwnd

def get_window_title(hwnd: int) -> str:
    length = user32.GetWindowTextLengthW(hwnd)
    if length == 0:
        return "<Untitled>"
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    return buf.value


def get_client_screen_rect(hwnd: int) -> tuple[int, int, int, int]:
    rect = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rect))
    pt = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    return pt.x, pt.y, rect.right - rect.left, rect.bottom - rect.top
