"""
小酒窝时钟 - Windows 桌面版
用 pywebview 承载同一套网页界面，数据存在本机 WebView2 的用户目录里。
"""
import os
import sys
import datetime
import webview

APP_TITLE = "小酒窝时钟"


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


def main():
    # WebView2 会缓存 file:// 页面，加时间戳参数确保每次拿到最新界面
    url = f"{asset('web', 'index.html')}?v={int(datetime.datetime.now().timestamp())}"
    window = webview.create_window(
        APP_TITLE,
        url=url,
        width=480,
        height=880,
        min_size=(380, 560),
        background_color="#08090d",
        frameless=True,      # 去掉系统标题栏
        easy_drag=False,     # 只允许标题栏区域拖拽
        maximized=True,      # 启动默认最大化，铺满屏幕展示宽屏布局
        js_api=Api(),
        text_select=False,
    )
    webview.start(
        private_mode=False,
        storage_path=storage_dir(),
        debug=False,
        icon=asset("icon.ico") if os.path.exists(asset("icon.ico")) else None,
    )


if __name__ == "__main__":
    main()
