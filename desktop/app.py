"""
专注时钟 - Windows 桌面版
用 pywebview 承载同一套网页界面，数据存在本机 WebView2 的用户目录里。
"""
import os
import sys
import datetime
import webview

APP_TITLE = "专注时钟"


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

    def save_backup(self, content, filename="专注时钟备份.json"):
        """弹出另存为对话框，把备份 JSON 写到用户选的位置"""
        try:
            win = webview.windows[0]
            result = win.create_file_dialog(
                webview.SAVE_DIALOG,
                directory=os.path.join(os.path.expanduser("~"), "Desktop"),
                save_filename=filename,
                file_types=("JSON 文件 (*.json)",),
            )
            path = result[0] if isinstance(result, (list, tuple)) and result else result
            if not path:
                return {"ok": False, "cancelled": True}
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return {"ok": True, "path": path}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": str(e)}


    def win_minimize(self):
        """自定义标题栏：最小化"""
        try:
            webview.windows[0].minimize()
        except Exception:  # noqa: BLE001
            pass

    def win_close(self):
        """自定义标题栏：关闭"""
        try:
            webview.windows[0].destroy()
        except Exception:  # noqa: BLE001
            pass


def main():
    # WebView2 会缓存 file:// 页面，加时间戳参数确保每次拿到最新界面
    url = f"{asset('web', 'index.html')}?v={int(datetime.datetime.now().timestamp())}"
    webview.create_window(
        APP_TITLE,
        url=url,
        width=480,
        height=880,
        min_size=(380, 560),
        background_color="#040507",
        frameless=True,      # 去掉系统标题栏
        easy_drag=False,     # 只允许标题栏区域拖拽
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
