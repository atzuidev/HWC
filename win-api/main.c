#include "hcc.h"
#include <stdio.h>

static ManagedWindow g_layers[MAX_LAYERS];
static int  g_layer_count = 0;
static int  g_active_idx  = 0;
static BOOL g_cleaned_up  = FALSE;
static HWND g_host_hwnd   = NULL;

static void cleanup_all(void) {
    if (g_cleaned_up) return;
    g_cleaned_up = TRUE;
    wprintf(L"\n[EXIT] Restoring original window frames and states...\n");
    for (int i = 0; i < g_layer_count; ++i) {
        bridge_restore_state(&g_layers[i]);
    }
    wprintf(L"[DONE] All windows restored safely.\n");
}

static BOOL WINAPI on_console_ctrl(DWORD ctrl_type) {
    (void)ctrl_type;
    cleanup_all();
    return FALSE;
}

static void sync_active_layer(BOOL activate) {
    if (g_layer_count < MAX_LAYERS) return;
    int x, y, w, h;
    bridge_get_client_screen_rect(g_host_hwnd, &x, &y, &w, &h);
    bridge_sync_rect(&g_layers[g_active_idx], x, y, w, h, activate);
}

static void apply_layer_visibility(void) {
    if (g_layer_count < MAX_LAYERS) return;
    sync_active_layer(TRUE);
    for (int i = 0; i < MAX_LAYERS; ++i) {
        bridge_set_visible(&g_layers[i], i == g_active_idx);
    }
    wchar_t title[320];
    swprintf(title, 320, L"Heterogeneous Window Containers  |  Layer %d/2: %ls",
             g_active_idx + 1, g_layers[g_active_idx].title);
    SetWindowTextW(g_host_hwnd, title);
}

static void handle_capture(void) {
    if (g_layer_count >= MAX_LAYERS) {
        wprintf(L"[INFO] Both layers captured. Use Alt+F11 to toggle or Ctrl+F11 to exit.\n");
        return;
    }
    HWND hwnd = bridge_get_root_foreground();
    if (!hwnd || hwnd == g_host_hwnd || (g_layer_count == 1 && g_layers[0].hwnd == hwnd)) {
        wprintf(L"[WARN] Invalid or duplicate window. Click target window and press F11.\n");
        return;
    }
    bridge_capture_init(&g_layers[g_layer_count], hwnd);
    wprintf(L"[CAPTURED] Layer %d: '%ls' (HWND=%p)\n", g_layer_count + 1, g_layers[g_layer_count].title, hwnd);
    g_layer_count++;

    if (g_layer_count == MAX_LAYERS) {
        wprintf(L"[READY] Embedding layers into Heterogeneous Window Container...\n");
        ShowWindow(g_host_hwnd, SW_SHOW);
        UpdateWindow(g_host_hwnd);
        for (int i = 0; i < MAX_LAYERS; ++i) {
            bridge_strip_borders(&g_layers[i], g_host_hwnd);
        }
        g_active_idx = 0;
        apply_layer_visibility();
    }
}

static LRESULT CALLBACK host_wnd_proc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    if (msg == WM_ERASEBKGND) return 1;
    if (msg == WM_MOVE || msg == WM_SIZE) {
        sync_active_layer(FALSE);
    } else if (msg == WM_CLOSE || msg == WM_DESTROY) {
        cleanup_all();
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(hwnd, msg, wp, lp);
}

int wmain(void) {
    SetProcessDPIAware();
    SetConsoleCtrlHandler(on_console_ctrl, TRUE);

    HINSTANCE hinst = GetModuleHandleW(NULL);
    WNDCLASSEXW wc = { sizeof(wc), 0, host_wnd_proc, 0, 0, hinst, NULL, LoadCursorW(NULL, IDC_ARROW), NULL, NULL, L"HCC_HostC", NULL };
    RegisterClassExW(&wc);
    g_host_hwnd = CreateWindowExW(0, L"HCC_HostC", L"Heterogeneous Window Containers", WS_OVERLAPPEDWINDOW,
                                  CW_USEDEFAULT, CW_USEDEFAULT, 1024, 720, NULL, NULL, hinst, NULL);

    RegisterHotKey(NULL, HK_CAPTURE, MOD_NOREPEAT, VK_F11);
    RegisterHotKey(NULL, HK_TOGGLE,  MOD_ALT | MOD_NOREPEAT, VK_F11);
    RegisterHotKey(NULL, HK_EXIT,    MOD_CONTROL | MOD_NOREPEAT, VK_F11);

    wprintf(L"=== Heterogeneous Window Containers (Native C11) ===\n");
    wprintf(L"1. Click FIRST window (e.g. Explorer.exe) and press F11.\n");
    wprintf(L"2. Click SECOND window (e.g. cmd.exe) and press F11.\n");
    wprintf(L"   -> Alt+F11: toggle layers | Ctrl+F11: unmerge and exit.\n\n");

    MSG msg;
    while (GetMessageW(&msg, NULL, 0, 0) > 0) {
        if (msg.message == WM_HOTKEY) {
            if (msg.wParam == HK_CAPTURE) handle_capture();
            else if (msg.wParam == HK_TOGGLE && g_layer_count == MAX_LAYERS) { g_active_idx = 1 - g_active_idx; apply_layer_visibility(); }
            else if (msg.wParam == HK_EXIT) { cleanup_all(); PostQuitMessage(0); }
        }
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    cleanup_all();
    return 0;
}
