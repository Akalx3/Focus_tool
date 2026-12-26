"""
小酒窝时钟 - Windows 桌面版
用 pywebview 承载同一套网页界面，数据存在本机 WebView2 的用户目录里。
"""
import os
import sys
import ctypes
from ctypes import wintypes
import datetime
import webview

APP_TITLE = "小酒窝时钟"

# 还原后的默认窗口（16:10），也是桌面壳等比例缩放的基准比例
DEFAULT_W, DEFAULT_H = 1080, 675
MIN_W, MIN_H = 640, 400


class _RECT(ctypes.Structure):
    _fields_ = [
        ("left", wintypes.LONG),
        ("top", wintypes.LONG),
        ("right", wintypes.LONG),
        ("bottom", wintypes.LONG),
    ]


if os.name == "nt":
    _user32 = ctypes.windll.user32
    _user32.SetWindowPos.argtypes = [
        wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
        ctypes.c_int, ctypes.c_int, ctypes.c_uint,
    ]
    _user32.SetWindowPos.restype = wintypes.BOOL
    _user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(_RECT)]
    _user32.GetWindowRect.restype = wintypes.BOOL
    _user32.IsZoomed.argtypes = [wintypes.HWND]
    _user32.IsZoomed.restype = wintypes.BOOL
    _user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    _user32.ShowWindow.restype = wintypes.BOOL
    try:
        _user32.GetDpiForWindow.argtypes = [wintypes.HWND]
        _user32.GetDpiForWindow.restype = wintypes.UINT
    except AttributeError:
        pass
    _user32.SystemParametersInfoW.argtypes = [
        wintypes.UINT, wintypes.UINT, ctypes.c_void_p, wintypes.UINT,
    ]
    _user32.SystemParametersInfoW.restype = wintypes.BOOL


def asset(*parts):
    """兼容 PyInstaller 打包后的资源路径；开发时回退到项目根目录"""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(base, *parts)
    if not os.path.exists(p):
        p = os.path.join(os.path.dirname(base), *parts)
    return p


def storage_dir():
    d = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "FocusClock")
    os.makedirs(d, exist_ok=True)
    return d


class Api:
    """暴露给网页调用的本地能力"""

    def _save_text(self, content, filename, file_types):
        """弹出另存为对话框，把文本写到用户选的位置"""
        try:
            win = webview.windows[0]
            result = win.create_file_dialog(
                webview.SAVE_DIALOG,
                directory=os.path.join(os.path.expanduser("~"), "Desktop"),
                save_filename=filename,
                file_types=file_types,
            )
            path = result[0] if isinstance(result, (list, tuple)) and result else result
            if not path:
                return {"ok": False, "cancelled": True}
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(content)
            return {"ok": True, "path": path}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": str(e)}

    def save_backup(self, content, filename="小酒窝时钟备份.json"):
        """弹出另存为对话框，把备份 JSON 写到用户选的位置"""
        return self._save_text(content, filename, ("JSON 文件 (*.json)",))

    def save_csv(self, content, filename="小酒窝时钟记录.csv"):
        """弹出另存为对话框，把 CSV 表格写到用户选的位置"""
        return self._save_text(content, filename, ("CSV 表格 (*.csv)",))

    def _hwnd(self):
        """取无边框窗口的原生句柄，供移动/缩放调用"""
        win = webview.windows[0]
        handle = win.native.Handle
        try:
            return int(handle.ToInt64())
        except Exception:  # noqa: BLE001
            return int(handle)

    @staticmethod
    def _dpi_scale(hwnd):
        """逻辑像素 → 物理像素的缩放比（兼容 125%/150% 等系统缩放）"""
        try:
            dpi = _user32.GetDpiForWindow(hwnd)
            if dpi:
                return dpi / 96.0
        except Exception:  # noqa: BLE001
            pass
        return 1.0

    def win_get_bounds(self):
        """返回窗口当前的逻辑像素位置、尺寸与最大化状态"""
        try:
            hwnd = self._hwnd()
            rc = _RECT()
            _user32.GetWindowRect(hwnd, ctypes.byref(rc))
            scale = self._dpi_scale(hwnd)
            return {
                "ok": True,
                "x": round(rc.left / scale),
                "y": round(rc.top / scale),
                "w": round((rc.right - rc.left) / scale),
                "h": round((rc.bottom - rc.top) / scale),
                "maximized": bool(_user32.IsZoomed(hwnd)),
            }
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": str(e)}

    def win_set_bounds(self, x, y, width, height):
        """按逻辑像素移动并调整窗口大小；若当前最大化会先还原再定位"""
        try:
            hwnd = self._hwnd()
            scale = self._dpi_scale(hwnd)
            if _user32.IsZoomed(hwnd):
                _user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            _user32.SetWindowPos(
                hwnd, None,
                int(round(float(x) * scale)),
                int(round(float(y) * scale)),
                int(round(float(width) * scale)),
                int(round(float(height) * scale)),
                0x0004 | 0x0010,  # SWP_NOZORDER | SWP_NOACTIVATE
            )
            return {"ok": True}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": str(e)}

    _mini_state = None

    def win_mini(self):
        """Switch the existing timer window on the WinForms UI thread."""
        from System import Action
        from System.Drawing import Rectangle, Size
        from System.Windows.Forms import FormWindowState, Screen
        form = webview.windows[0].native

        def switch():
            if self._mini_state is None:
                state = form.WindowState
                work = Screen.FromControl(form).WorkingArea
                form.WindowState = FormWindowState.Normal
                self._mini_state = (state, form.Bounds, form.MinimumSize, form.TopMost)
                scale = self._dpi_scale(self._hwnd())
                w, h = round(240 * scale), round(308 * scale)
                form.MinimumSize = Size(0, 0)
                form.Bounds = Rectangle(work.Right - w - 16, work.Top + 16, w, h)
                form.TopMost = True
            else:
                state, bounds, minimum, top = self._mini_state
                form.TopMost = top
                form.MinimumSize = minimum
                form.Bounds = bounds
                form.WindowState = state
                self._mini_state = None

        form.Invoke(Action(switch))
        return self._mini_state is not None

    def win_minimize(self):
        """自定义标题栏：最小化"""
        try:
            webview.windows[0].minimize()
        except Exception:  # noqa: BLE001
            pass

    def win_maximize(self):
        """自定义标题栏：最大化"""
        try:
            webview.windows[0].maximize()
        except Exception:  # noqa: BLE001
            pass

    def win_restore(self):
        """自定义标题栏：从最大化还原为窗口"""
        try:
            webview.windows[0].restore()
        except Exception:  # noqa: BLE001
            pass

    def __init__(self):
        self._fullscreen = False

    def win_fullscreen(self, keep_max=False):
        """自定义标题栏：切换全屏；退出时若之前是最大化则恢复最大化"""
        try:
            win = webview.windows[0]
            if not self._fullscreen:
                self._fullscreen = True
                win.toggle_fullscreen()
            else:
                self._fullscreen = False
                win.toggle_fullscreen()
                if keep_max:
                    win.maximize()
        except Exception:  # noqa: BLE001
            self._fullscreen = False

    def win_close(self):
        """自定义标题栏：关闭"""
        try:
            webview.windows[0].destroy()
        except Exception:  # noqa: BLE001
            pass

    def play_reward_sound(self, kind="reward"):
        """随机奖励提示音（触发 / 结束）；后台线程播放，避免阻塞界面"""
        try:
            if os.name != "nt":
                return {"ok": False}
            import threading
            import time
            import winsound

            if kind == "resume":
                seq = ((1319, 110), (988, 110), (784, 120), (988, 220))
            else:
                seq = ((784, 120), (988, 120), (1319, 240))

            def _run():
                try:
                    for freq, ms in seq:
                        winsound.Beep(int(freq), int(ms))
                        time.sleep(0.03)
                except Exception:  # noqa: BLE001
                    try:
                        winsound.MessageBeep(winsound.MB_ICONASTERISK)
                    except Exception:  # noqa: BLE001
                        pass

            threading.Thread(target=_run, daemon=True).start()
            return {"ok": True}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": str(e)}


def setup_native_window(window):
    """窗口显示前修正高 DPI 下的最大化区域偏移，并让还原后的浮窗在工作区居中。"""
    try:
        if os.name != "nt":
            return
        import clr
        from System.Drawing import Point, Rectangle
        from System.Windows.Forms import FormStartPosition

        form = window.native
        work = _RECT()
        _user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(work), 0)  # SPI_GETWORKAREA
        if work.right <= work.left or work.bottom <= work.top:
            return
        # WinForms 在 150%/200% 缩放下默认会把最大化窗口向右下偏移，显式限定为工作区
        form.MaximizedBounds = Rectangle(
            work.left, work.top, work.right - work.left, work.bottom - work.top
        )
        # 还原后的普通浮窗居中（物理像素）
        w, h = form.Width, form.Height
        form.StartPosition = FormStartPosition.Manual
        form.Location = Point(
            work.left + max(0, (work.right - work.left - w) // 2),
            work.top + max(0, (work.bottom - work.top - h) // 2),
        )
    except Exception:  # noqa: BLE001
        pass


def main():
    # WebView2 会缓存 file:// 页面，加时间戳参数确保每次拿到最新界面
    url = f"{asset('web', 'index.html')}?v={int(datetime.datetime.now().timestamp())}"
    window = webview.create_window(
        APP_TITLE,
        url=url,
        width=DEFAULT_W,
        height=DEFAULT_H,
        min_size=(MIN_W, MIN_H),
        background_color="#08090d",
        frameless=True,      # 去掉系统标题栏
        easy_drag=False,     # 只允许标题栏区域拖拽
        maximized=True,      # 启动默认最大化，铺满屏幕展示宽屏布局
        js_api=Api(),
        text_select=False,
    )
    window.events.before_show += lambda: setup_native_window(window)
    webview.start(
        private_mode=False,
        storage_path=storage_dir(),
        debug=False,
        icon=asset("icon.ico") if os.path.exists(asset("icon.ico")) else None,
    )


if __name__ == "__main__":
    main()
