# Heterogeneous Window Containers

A lightweight architectural proof-of-concept for Windows 10/11 that decouples the **UI layer** from the **execution shell** by merging independent executable windows (e.g., `Explorer.exe` + `cmd.exe` or `PowerShell`) into a single composite window frame with instant hotkey layer toggling.

Inspired by the classic `Ctrl+O` workflow in Norton Commander and Far Manager—extended to arbitrary native Windows applications.

## Download

Grab the latest standalone Windows binary (`hcc.exe`) or the full source/binary archive directly from the [Releases page](https://github.com/atzuidev/HWC/releases):

* **[Download hcc.exe (Latest Release)](https://github.com/atzuidev/HWC/releases/latest/download/hcc.exe)** — zero-dependency native executable for Windows 10/11.

## How It Works

Unlike traditional tabbed interfaces that only group homogeneous views, **Heterogeneous Window Containers** bind completely different processes into one unified frame without fragile `SetParent` reparenting:

1. **Root Window Capture:** Resolves the true top-level window via `GetAncestor(..., GA_ROOT)` regardless of which child control was clicked.
2. **Borderless Embedding:** Strips native window borders and title bars (`WS_CAPTION`, `WS_THICKFRAME`).
3. **Owned Z-Order Binding:** Assigns the composite host frame as the Win32 owner (`GWLP_HWNDPARENT`), ensuring embedded layers always stay above the host frame during dragging without breaking keyboard focus or console rendering.
4. **Safe Unmerge:** Automatically restores original window styles, owners, and screen coordinates on exit or console close (`SetConsoleCtrlHandler`).

## Repository Structure

```text
HWC/
├── python/          # Zero-dependency Python 3.10+ prototype (ctypes + Win32 API)
│   ├── main.py
│   ├── host_window.py
│   └── win32_bridge.py
└── win-api/         # Standalone native C11 / Win32 API implementation
    ├── hcc.h
    ├── win32_bridge.c
    └── main.c
```

## Quick Start

### Option A: Native C11 / Win32 API Binary (Recommended)

Build a standalone executable with zero external dependencies:

* **MSVC (`cl.exe`):**
  ```cmd
  cd win-api
  cl /O2 /W4 /MT main.c win32_bridge.c user32.lib /Fe:hcc.exe
  ```
* **MinGW-w64 / GCC:**
  ```cmd
  cd win-api
  gcc -O2 -Wall -Wextra -municode main.c win32_bridge.c -luser32 -o hcc.exe
  ```

### Option B: Python Prototype

Requires Windows 10/11 and Python 3.10+ (uses standard library only):

```cmd
cd python
python main.py
```

## Usage & Hotkeys

1. Open any two applications you want to combine (e.g., **File Explorer** and **cmd.exe** / **PowerShell**).
2. Run `hcc.exe` (or `python main.py`).
3. Click inside the first window and press **`F11`** to capture Layer 1.
4. Click inside the second window and press **`F11`** to capture Layer 2.
5. Press Alt+F11 to switch between two windows or Ctrl+F11 to un-capture all.

| Hotkey | Action |
| :--- | :--- |
| **`F11`** | Capture active foreground window into the container (2 layers) |
| **`Alt + F11`** | Toggle active layer (`Layer 1` <-> `Layer 2`) |
| **`Ctrl + F11`** | Unmerge windows, restore original frames, and exit |

## License

MIT — feel free to fork, extend to `N` layers, or port the concept to other windowing systems.
