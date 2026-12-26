#!/usr/bin/env bash
# 小酒窝时钟 - 安卓 APK 构建脚本（不依赖 Gradle，直接用 SDK 里的命令行工具）
set -euo pipefail

SDK="${ANDROID_HOME:-${LOCALAPPDATA:-$HOME/AppData/Local}/Android/Sdk}"
# 用 36 的 d8（34 的 d8 处理 Java 17 字节码会崩），其余工具用 34 的
BT="$SDK/build-tools/36.0.0"
[ -d "$BT" ] || BT="$SDK/build-tools/34.0.0"
AJ="$SDK/platforms/android-34/android.jar"
cd "$(dirname "$0")"

[ -f "$BT/aapt2.exe" ] || { echo "找不到 aapt2，检查 SDK 路径: $BT"; exit 1; }
[ -f "$AJ" ] || { echo "找不到 android.jar: $AJ"; exit 1; }

echo "==> 1/7 同步网页资源"
mkdir -p app/src/main/assets
cp ../web/index.html app/src/main/assets/index.html

echo "==> 2/7 清理并编译资源"
rm -rf build
mkdir -p build/classes build/dex dist
"$BT/aapt2.exe" compile --dir app/src/main/res -o build/res.zip

echo "==> 3/7 链接资源与清单"
# 清单里不写 package（Android Studio / AGP 8 要求由 build.gradle 的 namespace 指定），
# 这里给命令行 aapt2 生成一份带 package 的临时清单
python - <<'PY'
s = open('app/src/main/AndroidManifest.xml', encoding='utf-8').read()
s = s.replace('<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
              '<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.focusclock.app">', 1)
open('build/AndroidManifest.xml', 'w', encoding='utf-8').write(s)
PY
"$BT/aapt2.exe" link \
  -o build/base.apk \
  -I "$AJ" \
  --manifest build/AndroidManifest.xml \
  -R build/res.zip \
  -A app/src/main/assets \
  --min-sdk-version 24 \
  --target-sdk-version 34 \
  --version-code 3 \
  --version-name 1.2 \
  --auto-add-overlay

echo "==> 4/7 编译 Java"
find app/src/main/java -name "*.java" > build/sources.txt
javac -encoding UTF-8 -nowarn --release 17 -classpath "$AJ" -d build/classes @build/sources.txt

echo "==> 5/7 d8 转 dex"
find build/classes -name "*.class" > build/classlist.txt
java -cp "$BT/lib/d8.jar" com.android.tools.r8.D8 \
  --lib "$AJ" --min-api 24 --output build/dex @build/classlist.txt

echo "==> 6/7 打包 dex"
python - <<'PY'
import shutil, zipfile
shutil.copy('build/base.apk', 'build/withdex.apk')
with zipfile.ZipFile('build/withdex.apk', 'a', zipfile.ZIP_DEFLATED) as z:
    z.write('build/dex/classes.dex', 'classes.dex')
print('    classes.dex 已写入')
PY

echo "==> 7/7 对齐并签名"
"$BT/zipalign.exe" -p -f 4 build/withdex.apk build/aligned.apk

KS="keystore/focusclock.jks"
mkdir -p keystore
if [ ! -f "$KS" ]; then
  echo "    生成签名密钥（首次构建）"
  JHOME="$(java -XshowSettings:properties -version 2>&1 | sed -n 's/.*java.home = //p' | head -1 | tr -d '\r')"
  KEYTOOL="$JHOME/bin/keytool.exe"
  [ -f "$KEYTOOL" ] || KEYTOOL=keytool
  "$KEYTOOL" -genkeypair -v -keystore "$KS" -alias focusclock \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass focusclock -keypass focusclock \
    -dname "CN=FocusClock, OU=Personal, O=Personal, L=Shanghai, C=CN" >/dev/null 2>&1
  echo "    密钥已生成：$KS（密码 focusclock，请勿丢失，否则无法覆盖安装升级）"
fi

OUT="dist/小酒窝时钟-1.2.apk"
java -jar "$BT/lib/apksigner.jar" sign \
  --ks "$KS" --ks-pass pass:focusclock --key-pass pass:focusclock \
  --out "$OUT" build/aligned.apk

java -jar "$BT/lib/apksigner.jar" verify "$OUT" >/dev/null && echo "    签名校验通过"
ls -lh "$OUT"
echo "构建完成：android/$OUT"
