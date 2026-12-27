import ctypes
from win32_bridge import ManagedWindow, get_foreground_hwnd, get_client_screen_rect
from host_window import ContainerHostWindow


class CompositeContainerApp:
    """Orchestrates heterogeneous window capturing, layer toggling, and safe cleanup."""

    def __init__(self):
        self.layers: list[ManagedWindow] = []
        self.active_idx: int = 0
        self.cleaned_up: bool = False
        self.host = ContainerHostWindow(
            on_capture=self.handle_capture,
            on_toggle=self.handle_toggle,
            on_geometry_change=self.sync_active_layer,
            on_exit=self.cleanup,
        )

    def handle_capture(self):
        if len(self.layers) >= 2:
            print("[INFO] Both layers are already captured. Press Ctrl+~ to toggle or Ctrl+F12 to exit.")
            return

        hwnd = get_foreground_hwnd()
        if not hwnd or hwnd == self.host.hwnd or any(w.hwnd == hwnd for w in self.layers):
            print("[WARN] Invalid or already captured window. Click target window and press F11.")
            return

        win = ManagedWindow(hwnd)
        self.layers.append(win)
        print(f"[CAPTURED] Layer {len(self.layers)}: '{win.title}' (HWND={hwnd})")

        if len(self.layers) == 2:
            self._activate_container_mode()

    def _activate_container_mode(self):
        print("[READY] Embedding layers into Heterogeneous Window Container...")
        self.host.show_frame()
        for win in self.layers:
            win.strip_borders(self.host.hwnd)
        self.active_idx = 0
        self.apply_layer_visibility()

    def apply_layer_visibility(self):
        if len(self.layers) < 2:
            return
        x, y, w, h = get_client_screen_rect(self.host.hwnd)
        for idx, win in enumerate(self.layers):
            is_active = (idx == self.active_idx)
            if is_active:
                win.sync_to_rect(x, y, w, h, activate=True)
            win.set_visible(is_active)

        active_title = self.layers[self.active_idx].title
        self.host.set_title(f"Heterogeneous Window Containers  |  Layer {self.active_idx + 1}/2: {active_title}")

    def handle_toggle(self):
        if len(self.layers) < 2:
            return
        self.active_idx = 1 - self.active_idx
        self.apply_layer_visibility()

    def sync_active_layer(self):
        if len(self.layers) < 2:
            return
        x, y, w, h = get_client_screen_rect(self.host.hwnd)
        self.layers[self.active_idx].sync_to_rect(x, y, w, h, activate=False)

    def cleanup(self):
        if self.cleaned_up:
            return
        self.cleaned_up = True
        print("\n[EXIT] Restoring original window frames and states...")
        for win in self.layers:
            win.restore_state()
        print("[DONE] All windows restored safely.")

    def run(self):
        print("=== Heterogeneous Window Containers (Prototype) ===")
        print("1. Click your FIRST window (e.g. Explorer.exe) and press F11.")
        print("2. Click your SECOND window (e.g. cmd.exe) and press F11.")
        print("   -> Use Ctrl+~ to toggle layers (like Ctrl+O in Far).")
        print("   -> Press Ctrl+F12 (or close the host window) to unmerge and exit.\n")
        try:
            self.host.run_loop()
        finally:
            self.cleanup()


if __name__ == "__main__":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    CompositeContainerApp().run()
