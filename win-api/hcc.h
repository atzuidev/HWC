#ifndef HCC_H
#define HCC_H

#define UNICODE
#define _UNICODE
#define WIN32_LEAN_AND_MEAN

#include <windows.h>

#define MAX_LAYERS 2

#define HK_CAPTURE 1
#define HK_TOGGLE  2
#define HK_EXIT    3

typedef struct {
    HWND     hwnd;
    LONG     orig_style;
    LONG_PTR orig_owner;
    RECT     orig_rect;
    wchar_t  title[256];
} ManagedWindow;

/* win32_bridge.c */
HWND bridge_get_root_foreground(void);
void bridge_capture_init(ManagedWindow *mw, HWND hwnd);
void bridge_strip_borders(ManagedWindow *mw, HWND owner_hwnd);
void bridge_restore_state(ManagedWindow *mw);
void bridge_sync_rect(ManagedWindow *mw, int x, int y, int w, int h, BOOL activate);
void bridge_set_visible(ManagedWindow *mw, BOOL visible);
void bridge_get_client_screen_rect(HWND hwnd, int *x, int *y, int *w, int *h);

#endif /* HCC_H */
