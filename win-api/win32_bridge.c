#include "hcc.h"

#define FRAME_MASK (WS_CAPTION | WS_THICKFRAME | WS_MINIMIZEBOX | WS_MAXIMIZEBOX | WS_SYSMENU)

HWND bridge_get_root_foreground(void) {
    HWND hwnd = GetForegroundWindow();
    if (!hwnd) {
        return NULL;
    }
    HWND root = GetAncestor(hwnd, GA_ROOT);
    return root ? root : hwnd;
}

void bridge_capture_init(ManagedWindow *mw, HWND hwnd) {
    mw->hwnd = hwnd;
    mw->orig_style = GetWindowLongW(hwnd, GWL_STYLE);
    mw->orig_owner = GetWindowLongPtrW(hwnd, GWLP_HWNDPARENT);
    GetWindowRect(hwnd, &mw->orig_rect);
    if (GetWindowTextW(hwnd, mw->title, 256) == 0) {
        lstrcpyW(mw->title, L"<Untitled>");
    }
}

void bridge_strip_borders(ManagedWindow *mw, HWND owner_hwnd) {
    if (!IsWindow(mw->hwnd)) {
        return;
    }
    ShowWindow(mw->hwnd, SW_RESTORE);
    SetWindowLongW(mw->hwnd, GWL_STYLE, mw->orig_style & ~FRAME_MASK);
    if (owner_hwnd) {
        SetWindowLongPtrW(mw->hwnd, GWLP_HWNDPARENT, (LONG_PTR)owner_hwnd);
    }
    UINT flags = SWP_FRAMECHANGED | SWP_NOZORDER | SWP_NOACTIVATE | SWP_NOMOVE | SWP_NOSIZE;
    SetWindowPos(mw->hwnd, NULL, 0, 0, 0, 0, flags);
}

void bridge_restore_state(ManagedWindow *mw) {
    if (!IsWindow(mw->hwnd)) {
        return;
    }
    SetWindowLongPtrW(mw->hwnd, GWLP_HWNDPARENT, mw->orig_owner);
    SetWindowLongW(mw->hwnd, GWL_STYLE, mw->orig_style);
    ShowWindow(mw->hwnd, SW_SHOW);
    int w = mw->orig_rect.right - mw->orig_rect.left;
    int h = mw->orig_rect.bottom - mw->orig_rect.top;
    SetWindowPos(mw->hwnd, HWND_TOP, mw->orig_rect.left, mw->orig_rect.top, w, h, SWP_FRAMECHANGED);
}

void bridge_sync_rect(ManagedWindow *mw, int x, int y, int w, int h, BOOL activate) {
    if (!IsWindow(mw->hwnd)) {
        return;
    }
    UINT flags = activate ? 0 : (SWP_NOACTIVATE | SWP_NOZORDER);
    SetWindowPos(mw->hwnd, HWND_TOP, x, y, w, h, flags);
}

void bridge_set_visible(ManagedWindow *mw, BOOL visible) {
    if (!IsWindow(mw->hwnd)) {
        return;
    }
    ShowWindow(mw->hwnd, visible ? SW_SHOW : SW_HIDE);
    if (visible) {
        SetForegroundWindow(mw->hwnd);
    }
}

void bridge_get_client_screen_rect(HWND hwnd, int *x, int *y, int *w, int *h) {
    RECT rc;
    POINT pt = {0, 0};
    GetClientRect(hwnd, &rc);
    ClientToScreen(hwnd, &pt);
    *x = pt.x;
    *y = pt.y;
    *w = rc.right - rc.left;
    *h = rc.bottom - rc.top;
}
