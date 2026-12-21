package app.sipacademy.pocket;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.res.AssetManager;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowInsets;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

import java.io.IOException;
import java.util.Collections;

/** Local-only host for the same player used by the web and iOS builds. */
public final class GameActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net";
    private WebView player;

    @Override
    @SuppressLint("SetJavaScriptEnabled")
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        FrameLayout shell = new FrameLayout(this);
        shell.setBackgroundResource(R.color.shell);
        if (Build.VERSION.SDK_INT >= 35) {
            // Android 15 enables edge-to-edge by default. Earlier versions already
            // lay out this activity within the system bars.
            shell.setOnApplyWindowInsetsListener((view, insets) -> {
                Insets safe = insets.getInsets(WindowInsets.Type.systemBars()
                        | WindowInsets.Type.displayCutout());
                view.setPadding(safe.left, safe.top, safe.right, safe.bottom);
                return WindowInsets.CONSUMED;
            });
        }
        player = new WebView(this);
        player.setBackgroundColor(getColor(R.color.shell));
        player.setOverScrollMode(View.OVER_SCROLL_NEVER);
        WebSettings settings = player.getSettings();
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setBlockNetworkLoads(true);
        settings.setDomStorageEnabled(true);
        settings.setJavaScriptEnabled(true);
        // The faceplate scales from a fractional root rem. WebView normally
        // imposes an 8px minimum and may apply the OS font zoom a second time.
        settings.setMinimumFontSize(1);
        settings.setMinimumLogicalFontSize(1);
        settings.setTextZoom(100);
        settings.setUseWideViewPort(true);
        settings.setMediaPlaybackRequiresUserGesture(true);
        player.setWebViewClient(new PlayerAssets(getAssets()));
        shell.addView(player);
        setContentView(shell);
        player.loadUrl("https://" + HOST + "/index.html?native=1");
    }

    @Override
    protected void onPause() {
        player.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        player.onResume();
    }

    @Override
    protected void onDestroy() {
        ((FrameLayout) player.getParent()).removeView(player);
        player.destroy();
        super.onDestroy();
    }

    private static final class PlayerAssets extends WebViewClient {
        private final AssetManager assets;

        PlayerAssets(AssetManager assets) {
            this.assets = assets;
        }

        private static String mime(String path) {
            if (path.endsWith(".html")) return "text/html";
            if (path.endsWith(".css")) return "text/css";
            if (path.endsWith(".js") || path.endsWith(".mjs")) return "text/javascript";
            if (path.endsWith(".json")) return "application/json";
            if (path.endsWith(".webmanifest")) return "application/manifest+json";
            if (path.endsWith(".wasm")) return "application/wasm";
            if (path.endsWith(".png")) return "image/png";
            if (path.endsWith(".svg")) return "image/svg+xml";
            if (path.endsWith(".woff2")) return "font/woff2";
            return "application/octet-stream";
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
            // The game stays on a single document. Never follow a link out of the app.
            return true;
        }

        @Override
        public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
            Uri uri = request.getUrl();
            String path = uri.getPath();
            if ("GET".equals(request.getMethod()) && "https".equals(uri.getScheme())
                    && HOST.equals(uri.getEncodedAuthority()) && path != null
                    && path.startsWith("/") && !path.contains("..") && !path.contains("\\")) {
                try {
                    String type = mime(path);
                    String encoding = type.startsWith("text/") ? "UTF-8" : null;
                    return new WebResourceResponse(type, encoding, 200, "OK",
                            Collections.singletonMap("Cache-Control", "no-store"),
                            assets.open("www" + path));
                } catch (IOException missing) {
                    // Respond locally even on a missing file.
                }
            }
            return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found",
                    Collections.emptyMap(), null);
        }
    }
}
