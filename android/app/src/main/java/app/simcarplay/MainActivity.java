package app.simcarplay;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;

/**
 * Full-screen landscape shell around the Sim CarPlay page served by the PC.
 * Asks for the PC address once (e.g. 192.168.1.50:8765) and remembers it.
 */
public class MainActivity extends Activity {
    private WebView web;
    private SharedPreferences prefs;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private boolean dialogShown = false;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 28) {
            getWindow().getAttributes().layoutInDisplayCutoutMode =
                    WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        }
        prefs = getSharedPreferences("simcarplay", MODE_PRIVATE);

        web = new WebView(this);
        web.setBackgroundColor(Color.BLACK);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        web.addJavascriptInterface(new Bridge(), "SimCarPlay");
        web.setWebViewClient(new WebViewClient() {
            @Override
            public void onReceivedError(WebView view, WebResourceRequest req, WebResourceError err) {
                if (!req.isForMainFrame()) return;
                view.loadData(offlinePage(), "text/html", "utf-8");
                handler.postDelayed(MainActivity.this::load, 3000);   // keep retrying until the PC is up
            }
        });
        setContentView(web);
        hideSystemBars();

        if (server().isEmpty()) askServer(); else load();
    }

    private String server() { return prefs.getString("server", ""); }

    private void load() {
        String s = server();
        if (s.isEmpty()) return;
        if (!s.startsWith("http")) s = "http://" + s;
        web.loadUrl(s);
    }

    private void askServer() {
        if (dialogShown) return;
        dialogShown = true;
        EditText input = new EditText(this);
        input.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        input.setHint("192.168.1.50:8765");
        input.setText(server());
        new AlertDialog.Builder(this)
                .setTitle("PC address")
                .setMessage("The address shown in the server window on the PC")
                .setView(input)
                .setCancelable(!server().isEmpty())
                .setPositiveButton("Connect", (d, w) -> {
                    String v = input.getText().toString().trim().replaceAll("/+$", "");
                    if (!v.isEmpty() && !v.matches(".*:\\d+$") && !v.startsWith("http")) v += ":8765";
                    prefs.edit().putString("server", v).apply();
                    load();
                })
                .setOnDismissListener(d -> { dialogShown = false; hideSystemBars(); })
                .show();
    }

    private String offlinePage() {
        return "<html><body style='background:#000;color:#fff;font-family:sans-serif;display:flex;"
                + "flex-direction:column;align-items:center;justify-content:center;height:100vh;margin:0'>"
                + "<h2 style='margin:0'>Connecting to PC…</h2>"
                + "<p style='color:#999'>" + server() + " · start start.bat on the PC</p>"
                + "<button onclick='SimCarPlay.changeServer()' style='margin-top:16px;padding:12px 22px;border-radius:999px;"
                + "border:0;background:#333;color:#fff;font-size:16px'>Change PC address</button></body></html>";
    }

    /** Called from the page (Home screen → "PC Address"). */
    private class Bridge {
        @JavascriptInterface
        public void changeServer() { handler.post(MainActivity.this::askServer); }
    }

    private void hideSystemBars() {
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController c = getWindow().getInsetsController();
            if (c != null) {
                c.hide(WindowInsets.Type.systemBars());
                c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
            }
        } else {
            getWindow().getDecorView().setSystemUiVisibility(
                    View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
                            | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                            | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
        }
    }

    @Override
    public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if (focus) hideSystemBars();
    }

    @Override
    public void onBackPressed() {
        // Back does nothing: no accidental exit mid-stage. Use the Home gesture to leave.
    }
}
