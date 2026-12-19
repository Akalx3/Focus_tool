# 小酒窝时钟

一个记录专注时长 + 走神次数的小工具。电脑端是独立 exe，手机端是安卓 APK，数据都存在本机。

## 怎么用

**开始专注**：点大圆按钮「开始专注」，可先填这次学什么（可不填）。
**记录走神**：发现自己走神时点「走神了 +1」，计时不中断，会顺手记下距上次走神多久。
**结束**：点「结束」→ 确认，本次时长和走神次数入库，自动跳到统计页。
**计时意外中断也没关系**：状态存在本地，关掉程序再打开会接着计时。
**电脑端全屏**：启动默认最大化铺满屏幕并展示宽屏封面布局；标题栏可最小化、最大化/还原、全屏（或按 `F11` 切换、`Esc` 退出全屏）、关闭，双击标题栏也可切换最大化。
**电脑端移动窗口**：按住标题栏拖动即可移动窗口；最大化时按住标题栏拖动会先还原为最近一次的窗口尺寸（首次为 1080×675），再跟随光标移动。
**电脑端缩放窗口**：窗口四边与四角共 8 个手柄都可拖动，且始终按 16:10 等比例缩放（最小 640×400，最大不超过当前屏幕工作区）；缩放时顶部会浮出当前尺寸提示（如 `1080 × 675 · 等比例 1.60`）。
**随机奖励**：开始专注后，下方会出现「随机奖励」面板。打开右侧开关后，每轮专注会在设定范围（默认 20~40 分钟，可在面板中改为 1~240 的整数分钟并保存）内随机触发一次奖励：触发时自动把本轮专注（含走神）记入统计，并进入 5 分钟奖励休息（显示倒计时，可提前结束休息或停止）；休息结束自动重新开始下一轮专注，并重新随机排程。奖励触发和结束都有提示音（网页合成铃声，桌面/安卓在无法解锁音频时自动改用原生提示音）。开关与时间范围会被记住；关闭开关后当前轮不再触发；休息时间不计入专注时长。

## 三个页面

- **计时**：开始 / 记录走神 / 结束
- **统计**：顶部可筛选记录（按标签、关键词、开始/结束日期，所有统计与历史随之联动），今日专注与走神、平均专注时长、走神频率（次/小时）、平均走神间隔、最近 14 天柱状图、本周 vs 上周、最佳专注时段排行、按「学什么」标签汇总（时长/次数/平均/走神率/占比）、历史记录（可编辑、删除或移入回收站）
- **数据**：导出 JSON 备份 / 导出 CSV 表格（Excel、WPS 可直接打开）/ 补录记录（手动补一条漏计的专注）/ 导入备份 / 回收站（单条恢复、全部还原、彻底删除、清空）/ 清空数据（原记录移入回收站，可恢复）

## 设计

视觉为《灵能百分百》同人漫画风：墨黑底 + 荧光绿 / 玫红 / 电光青 / 漫画纸白，粗墨线、网点与错位硬阴影。
封面（桌面宽屏）是贴了和纸胶带的海报封面与影山茂夫立绘：右下角待机用第一季官网微笑立绘（绿色灵能光晕），开始专注后交叉淡入为手游官方「紫电觉醒」立绘，同时切换紫红气场、上升光粒与「觉醒」小标签，结束或归零后回到待机；背后有缓慢旋转的手绘灵能光环（专注中加速变亮）。计时器是一颗带网点与墨线描边的荧光绿「灵能球」，开始专注后四周迸出集中线并盖下「100%」印章。
小酒窝用于应用图标、桌面标题栏、页眉与「零走神」徽章，灵幻新隆与觉醒画面用于统计卡片贴纸。
动效克制：静止时仅灵能光环缓慢旋转与立绘轻微浮动，专注中增加人像切换/紫气粒子、集中线与印章弹入，点「走神了」时按钮轻抖；系统开启「减少动态效果」时自动降级（关闭浮动、光环与粒子动画）。
人物素材以 data URI 内嵌在 `web/index.html` 中（单文件、离线可用、无外链），仅作个人学习自用；右下角立绘源文件为 `tools/mob_idle.webp`（第一季微笑）与 `tools/mob_run.webp`（觉醒形态）。

## 文件位置

```
focus_tool/
├─ dist/小酒窝时钟.exe             ← 电脑端，双击即用（约 13 MB，无需安装）
├─ android/dist/小酒窝时钟-1.0.apk  ← 手机端，传到安卓机安装（约 450 KB）
├─ web/index.html                 ← 核心界面（计算机与安卓共用这一份）
├─ desktop/app.py                 ← 桌面壳（pywebview，启动最大化）
├─ android/                       ← 安卓壳工程 + build.sh 一键编译
└─ tools/make_icon.py             ← 图标生成脚本（小酒窝素材 tools/icon_src.png）
```

## 数据说明（重要）

- 数据只存在**本机**：电脑版在 `%APPDATA%\FocusClock`（为兼容旧数据保留了原目录名），安卓版在应用私有目录。两端**不会自动同步**。
- 想换设备：旧设备「数据 → 导出备份」，得到 JSON；新设备「数据 → 导入备份」选这个文件即可（自动合并去重）。
- 想要表格分析：在「数据 → 导出 CSV」得到带 UTF-8 BOM 的 CSV，字段含日期、开始/结束时间、时长（分钟/秒）、标签、走神次数与各次走神时间点。
- 删除或清空数据不会立刻销毁记录，而是先移入「数据」页底部的回收站（最多保留 500 条，按删除时间从旧到新淘汰），可单条恢复、一键全部还原或彻底删除。
- 备份 JSON 与 CSV 导出文件：安卓版保存在系统「下载」目录；电脑版会弹出另存为对话框（默认桌面）。
- 卸载安卓 App 或清理浏览器数据会丢记录，换设备前先导出。
- 应用显示名改为「小酒窝时钟」，但安卓包名（`com.focusclock.app`）、签名密钥与数据目录未变，可直接覆盖安装，旧记录和旧备份都继续有效。

## 重新编译

电脑端（需要 Python 3.9+，首次先 `pip install pywebview pyinstaller`），在项目根目录执行：

```bash
python -m PyInstaller --onefile --noconsole --name FocusClock \
  --icon tools/icon.ico \
  --add-data "web;web" --add-data "tools/icon.ico;." \
  --hidden-import webview.platforms.edgechromium \
  --hidden-import webview.platforms.winforms \
  --distpath dist --workpath build desktop/app.py
mv dist/FocusClock.exe "dist/小酒窝时钟.exe"
```

（不要加 `--specpath build`，否则相对资源路径会按 `build/` 解析而找不到 `web`。）

安卓端（需要 JDK 17+ 和 Android SDK 的 build-tools、platforms/android-34）：

```bash
cd android && bash build.sh
```

签名密钥在 `android/keystore/focusclock.jks`（密码 `focusclock`）。**别删**：以后升级必须用同一把钥匙，否则只能卸载重装、数据丢失。

### 用 Android Studio 打开（推荐）

`android/` 目录本身就是标准的 Gradle 工程（AGP 8.13.2 + Gradle 8.13），可以直接在 Android Studio 里打开：

1. Android Studio → **Open** → 选择 `focus_tool/android` 文件夹（不是 `app`），等待 Gradle Sync 完成。
2. 点击工具栏 ▶ Run，选真机或模拟器即可安装运行（调试包与正式包都用 `keystore/focusclock.jks` 签名，可直接覆盖旧版、不丢数据）。
3. 改完 `web/index.html` 后无需手动复制：`app/build.gradle` 里的 `syncWebAssets` 任务会在每次构建前自动把核心界面同步进 `app/src/main/assets/index.html`。
4. 构建正式包：**Build → Build App Bundle(s) / APK(s) → Build APK(s)**，产物在 `android/app/build/outputs/apk/release/app-release.apk`；也可以命令行 `cd android && ./gradlew assembleRelease`。

注意事项：

- **Gradle JDK 必须选 17**（Gradle 8.13 不支持 JDK 25）。本机 `.idea/gradle.xml` 已预设为 `jbr-17`；如果 Sync 报 `Unsupported class file major version 69` 之类的错，到 **Settings → Build, Execution, Deployment → Build Tools → Gradle → Gradle JDK** 改成 `jbr-17` 或任意 JDK 17 即可。
- `android/local.properties`（记录本机 SDK 路径）和 `.idea/` 是每台电脑自己的配置，已被 `.gitignore` 忽略，首次打开时 Studio 会自动生成 `local.properties`。
- `build.sh` 仍然可用，它不依赖 Gradle，直接用 SDK 命令行工具打包，输出到 `android/dist/小酒窝时钟-1.0.apk`。两种方式共用同一把签名钥匙。

## 改界面

所有界面逻辑都在 `web/index.html` 一个文件里（原生 JS，无依赖）。改完：

- 直接双击 `web/index.html` 用浏览器看效果（数据存在浏览器里，仅供调试；桌面标题栏与最大化/全屏按钮只在 exe 里出现）
- 重新执行上面的两条打包命令，就会同步进 exe 和 APK（安卓构建脚本会自动把 `web/index.html` 复制到 `android/app/src/main/assets/index.html`）
