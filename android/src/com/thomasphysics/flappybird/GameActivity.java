package com.thomasphysics.flappybird;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.WebView;

public final class GameActivity extends Activity {
    private WebView game;

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        game = new WebView(this);
        game.setBackgroundColor(0xff100e22);
        game.getSettings().setJavaScriptEnabled(true);
        game.getSettings().setDomStorageEnabled(true);
        game.getSettings().setAllowFileAccess(false);
        game.getSettings().setAllowContentAccess(false);
        game.getSettings().setBlockNetworkLoads(true);
        setContentView(game);
        game.loadUrl("file:///android_asset/index.html");
    }

    @Override
    protected void onPause() {
        game.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        game.onResume();
    }

    @Override
    protected void onDestroy() {
        setContentView(new android.widget.FrameLayout(this));
        game.destroy();
        super.onDestroy();
    }
}
