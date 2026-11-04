# 专注时钟

一个记录专注时长 + 走神次数的小工具。电脑端是独立 exe，手机端是安卓 APK，数据都存在本机。

## 怎么用

**开始专注**：点大圆按钮「开始专注」，可先填这次学什么（可不填）。
**记录走神**：发现自己走神时点「走神了 +1」，计时不中断，会顺手记下距上次走神多久。
**结束**：点「结束」→ 确认，本次时长和走神次数入库，自动跳到统计页。
**计时意外中断也没关系**：状态存在本地，关掉程序再打开会接着计时。

## 三个页面

- **计时**：开始 / 记录走神 / 结束
- **统计**：今日专注与走神、平均专注时长、走神频率（次/小时）、平均走神间隔、最近 14 天柱状图、本周 vs 上周、最佳专注时段排行、历史记录（可单条删除）
- **数据**：导出 JSON 备份 / 导入备份 / 清空

## 设计

视觉参考 Framer 的 Orbit 模板：纯黑底 + 蓝色辉光、行星与轨道光点作为计时主体、极简无衬线大字、细边玻璃卡片、浅蓝胶囊按钮。
动效包括：星球光晕呼吸、沿轨道缓慢绕行的光点（专注中提速）、滚动渐入、桌面端鼠标柔光、噪点质感。系统开启「减少动态效果」时自动降级。

## 文件位置

```
focus_tool/
├─ dist/专注时钟.exe              ← 电脑端，双击即用（13 MB，无需安装）
├─ android/dist/专注时钟-1.0.apk   ← 手机端，传到安卓机安装（61 KB）
├─ web/index.html                 ← 核心界面（计算机与安卓共用这一份）
├─ desktop/app.py                 ← 桌面壳（pywebview）
├─ android/                       ← 安卓壳工程 + build.sh 一键编译
└─ tools/make_icon.py             ← 图标生成脚本
```

## 数据说明（重要）

- 数据只存在**本机**：电脑版在 `%APPDATA%\FocusClock`，安卓版在应用私有目录。两端**不会自动同步**。
- 想换设备：旧设备「数据 → 导出备份」，得到 JSON；新设备「数据 → 导入备份」选这个文件即可（自动合并去重）。
- 安卓版导出的备份文件在系统「下载」目录。
- 卸载安卓 App 或清理浏览器数据会丢记录，换设备前先导出。

## 重新编译

电脑端（需要 Python 3.9+，首次先 `pip install pywebview pyinstaller`）：

```bash
python -m PyInstaller --onefile --noconsole --name FocusClock \
  --icon tools/icon.ico \
  --add-data "web;web" --add-data "tools/icon.ico;." \
  --hidden-import webview.platforms.edgechromium \
  --hidden-import webview.platforms.winforms \
  --distpath dist --workpath build --specpath build desktop/app.py
```

安卓端（需要 JDK 17+ 和 Android SDK 的 build-tools、platforms/android-34）：

```bash
cd android && bash build.sh
```

签名密钥在 `android/keystore/focusclock.jks`（密码 `focusclock`）。**别删**：以后升级必须用同一把钥匙，否则只能卸载重装、数据丢失。

## 改界面

所有界面逻辑都在 `web/index.html` 一个文件里（原生 JS，无依赖）。改完：

- 直接双击 `web/index.html` 用浏览器看效果（数据存在浏览器里，仅供调试）
- 重新执行上面的两条打包命令，就会同步进 exe 和 APK
