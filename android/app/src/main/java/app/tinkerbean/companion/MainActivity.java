package app.tinkerbean.companion;

import com.getcapacitor.BridgeActivity;
import android.os.Bundle;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.drawable.ColorDrawable;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsControllerCompat;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle state) {
        registerPlugin(TinkerbeanAppearancePlugin.class);
        registerPlugin(PocketSyncPlugin.class);
        super.onCreate(state);
        String preference = getSharedPreferences("CapacitorStorage", MODE_PRIVATE)
            .getString("tinkerbean.appearance.v1", "system");
        boolean systemDark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
        applyAppearance("dark".equals(preference) || (!"light".equals(preference) && systemDark));
    }

    @SuppressWarnings("deprecation")
    public void applyAppearance(boolean dark) {
        setTheme(dark ? R.style.AppTheme_NoActionBar_Dark : R.style.AppTheme_NoActionBar);
        int background = Color.parseColor(dark ? "#171e19" : "#faf9f5");
        getWindow().setBackgroundDrawable(new ColorDrawable(background));
        getWindow().getDecorView().setBackgroundColor(background);
        getWindow().setStatusBarColor(background);
        getWindow().setNavigationBarColor(background);
        if (getBridge() != null) getBridge().getWebView().setBackgroundColor(background);
        WindowInsetsControllerCompat bars = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        bars.setAppearanceLightStatusBars(!dark);
        bars.setAppearanceLightNavigationBars(!dark);
    }
}
