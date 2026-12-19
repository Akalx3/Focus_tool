package com.focusclock.app;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.ContentValues;
import android.content.Intent;
import android.graphics.Color;
import android.media.AudioManager;
import android.media.ToneGenerator;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.provider.MediaStore;
import android.view.View;
import android.view.Window;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;

public class MainActivity extends Activity {

    private static final int REQ_FILE_PICK = 1001;

    private WebView webView;
    private ValueCallback<Uri[]> filePathCallback;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        Window w = getWindow();
        w.setStatusBarColor(Color.parseColor("#08090d"));
        w.setNavigationBarColor(Color.parseColor("#08090d"));
        // 深色界面：状态栏/导航栏用浅色图标（不加 LIGHT_* 标志）
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            w.getDecorView().setSystemUiVisibility(
                    View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
        }

        webView = new WebView(this);
        webView.setBackgroundColor(Color.parseColor("#08090d"));
        setContentView(webView);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);          // 让 localStorage 正常工作
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setTextZoom(100);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);

        webView.setWebViewClient(new WebViewClient());
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback,
                                             FileChooserParams params) {
                filePathCallback = callback;
                try {
                    startActivityForResult(params.createIntent(), REQ_FILE_PICK);
                    return true;
                } catch (Exception e) {
                    filePathCallback = null;
                    return false;
                }
            }
        });

        webView.addJavascriptInterface(new Bridge(), "AndroidBridge");
        webView.loadUrl("file:///android_asset/index.html");
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == REQ_FILE_PICK) {
            if (filePathCallback != null) {
                Uri[] results = null;
                if (resultCode == Activity.RESULT_OK && data != null) {
                    if (data.getClipData() != null) {
                        int n = data.getClipData().getItemCount();
                        results = new Uri[n];
                        for (int i = 0; i < n; i++) {
                            results[i] = data.getClipData().getItemAt(i).getUri();
                        }
                    } else if (data.getData() != null) {
                        results = new Uri[]{data.getData()};
                    }
                }
                filePathCallback.onReceiveValue(results);
                filePathCallback = null;
            }
            return;
        }
        super.onActivityResult(requestCode, resultCode, data);
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }

    /** 暴露给网页的本地能力：把备份 JSON 写进「下载」目录，以及随机奖励提示音 */
    private class Bridge {
        private ToneGenerator rewardTone;
        private final Handler rewardToneHandler = new Handler(Looper.getMainLooper());

        /** 随机奖励提示音：kind 为 reward（触发）或 resume（结束），由原生 ToneGenerator 播放 */
        @JavascriptInterface
        public void playRewardSound(String kind) {
            runOnUiThread(() -> {
                try {
                    final ToneGenerator gen = new ToneGenerator(AudioManager.STREAM_MUSIC, 85);
                    rewardTone = gen;
                    int tone = "resume".equals(kind)
                            ? ToneGenerator.TONE_PROP_ACK
                            : ToneGenerator.TONE_PROP_BEEP2;
                    gen.startTone(tone, 450);
                    rewardToneHandler.postDelayed(() -> {
                        try {
                            gen.release();
                        } catch (Exception ignored) {
                        }
                        if (rewardTone == gen) rewardTone = null;
                    }, 900);
                } catch (Exception e) {
                    // 提示音失败不影响计时
                }
            });
        }

        @JavascriptInterface
        public String saveBackup(String json, String filename) {
            try {
                byte[] bytes = json.getBytes(StandardCharsets.UTF_8);
                boolean isCsv = filename != null && filename.toLowerCase().endsWith(".csv");
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    ContentValues cv = new ContentValues();
                    cv.put(MediaStore.MediaColumns.DISPLAY_NAME, filename);
                    cv.put(MediaStore.MediaColumns.MIME_TYPE, isCsv ? "text/csv" : "application/json");
                    cv.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
                    Uri uri = getContentResolver()
                            .insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
                    if (uri == null) return "保存失败：无法创建文件";
                    OutputStream os = getContentResolver().openOutputStream(uri);
                    if (os == null) return "保存失败：无法写入";
                    os.write(bytes);
                    os.flush();
                    os.close();
                    return "已保存到 下载/" + filename;
                }
                // Android 9 及以下：写到应用专属目录
                File dir = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS);
                if (dir == null) dir = getFilesDir();
                if (!dir.exists()) dir.mkdirs();
                File f = new File(dir, filename);
                FileOutputStream fos = new FileOutputStream(f);
                fos.write(bytes);
                fos.flush();
                fos.close();
                return "已保存到 " + f.getAbsolutePath();
            } catch (Exception e) {
                return "保存失败：" + e.getMessage();
            }
        }
    }
}
