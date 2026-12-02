package app.perviyhod;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

public class MainActivity extends Activity {
    private WebView web;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);          // прогресс уроков хранится в localStorage
        s.setAllowFileAccess(true);
        s.setTextZoom(100);
        web.setOverScrollMode(WebView.OVER_SCROLL_NEVER);
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                Uri u = req.getUrl();
                if ("file".equals(u.getScheme())) return false;
                startActivity(new Intent(Intent.ACTION_VIEW, u));
                return true;
            }
        });
        setContentView(web);
        if (savedInstanceState != null) web.restoreState(savedInstanceState);
        else web.loadUrl("file:///android_asset/www/index.html#lessons");
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    public void onBackPressed() {
        // «Назад» возвращает к списку уроков, а из списка закрывает приложение.
        web.evaluateJavascript(
            "(function(){var v=['lesson','puzzle'].find(function(x){return !document.getElementById('v-'+x).hidden});" +
            "if(v){location.hash='';location.hash=(v==='lesson'?'#lessons':'#puzzles');return 'ok'}" +
            "if(location.hash!=='#lessons'&&location.hash!==''){location.hash='#lessons';return 'ok'}return 'exit'})()",
            r -> { if (r != null && r.contains("exit")) finish(); });
    }
}
