package app.tinkerbean.companion;

import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.JSObject;
import android.content.res.Configuration;

/** Matches the native inset surfaces to the WebView's chosen color theme. */
@CapacitorPlugin(name = "TinkerbeanAppearance")
public class TinkerbeanAppearancePlugin extends Plugin {
    private JSObject systemTheme(Configuration configuration) {
        JSObject value = new JSObject();
        value.put("dark", (configuration.uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES);
        return value;
    }

    @PluginMethod
    public void getSystemTheme(PluginCall call) {
        call.resolve(systemTheme(getContext().getResources().getConfiguration()));
    }

    @Override
    protected void handleOnConfigurationChanged(Configuration configuration) {
        notifyListeners("systemThemeChanged", systemTheme(configuration), true);
    }

    @PluginMethod
    public void setTheme(PluginCall call) {
        boolean dark = Boolean.TRUE.equals(call.getBoolean("dark", false));
        getActivity().runOnUiThread(() -> {
            ((MainActivity) getActivity()).applyAppearance(dark);
            call.resolve();
        });
    }
}
