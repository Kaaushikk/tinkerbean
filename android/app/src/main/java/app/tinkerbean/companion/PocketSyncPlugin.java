package app.tinkerbean.companion;

import android.app.Activity;
import androidx.activity.result.ActivityResult;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.ActivityCallback;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.google.zxing.integration.android.IntentIntegrator;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.security.cert.CertificateException;
import java.security.cert.X509Certificate;
import java.util.Collections;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import javax.net.ssl.HttpsURLConnection;
import javax.net.ssl.SSLContext;
import javax.net.ssl.SSLHandshakeException;
import javax.net.ssl.TrustManager;
import javax.net.ssl.X509TrustManager;
import org.json.JSONObject;

@CapacitorPlugin(name = "PocketSync")
public class PocketSyncPlugin extends Plugin {
    private static final int MAX_BYTES = 2_000_000;
    private final ExecutorService network = Executors.newSingleThreadExecutor();

    @PluginMethod
    public void scan(PluginCall call) {
        IntentIntegrator scanner = new IntentIntegrator(getActivity());
        scanner.setDesiredBarcodeFormats(Collections.singletonList(IntentIntegrator.QR_CODE));
        scanner.setPrompt("Scan Tinkerbean’s pairing code on your laptop");
        scanner.setBeepEnabled(false);
        scanner.setOrientationLocked(false);
        getActivity().runOnUiThread(() -> startActivityForResult(call, scanner.createScanIntent(), "scanFinished"));
    }

    @ActivityCallback
    private void scanFinished(PluginCall call, ActivityResult result) {
        if (call == null) return;
        JSObject value = new JSObject();
        if (result.getResultCode() == Activity.RESULT_OK && result.getData() != null) {
            value.put("code", result.getData().getStringExtra("SCAN_RESULT"));
        }
        call.resolve(value);
    }

    @PluginMethod
    public void exchange(PluginCall call) {
        request(call, "/sync", 5500);
    }

    @PluginMethod
    public void exercise(PluginCall call) {
        request(call, "/exercise", 60000);
    }

    @PluginMethod
    public void visual(PluginCall call) {
        request(call, "/visual-tutor", 120000);
    }

    private void request(PluginCall call, String path, int readTimeout) {
        String host = call.getString("host", "");
        String pin = call.getString("pin", "");
        String token = call.getString("token", "");
        byte[] payload = call.getString("payload", "").getBytes(StandardCharsets.UTF_8);
        if (!privateHost(host) || !pin.matches("[a-f0-9]{64}") || !token.matches("[a-f0-9]{64}") || payload.length > MAX_BYTES) {
            call.reject("The pairing or progress data is invalid.");
            return;
        }
        network.execute(() -> send(call, host, pin, token, payload, path, readTimeout));
    }

    private static boolean privateHost(String host) {
        if (!host.matches("(?:0|[1-9][0-9]{0,2})(?:\\.(?:0|[1-9][0-9]{0,2})){3}")) return false;
        String[] parts = host.split("\\.");
        for (String part : parts) if (Integer.parseInt(part) > 255) return false;
        int first = Integer.parseInt(parts[0]);
        int second = Integer.parseInt(parts[1]);
        return first == 10 || (first == 172 && second >= 16 && second <= 31) || (first == 192 && second == 168);
    }

    private static void send(PluginCall call, String host, String pin, String token, byte[] payload, String path, int readTimeout) {
        HttpsURLConnection connection = null;
        try {
            SSLContext tls = SSLContext.getInstance("TLS");
            tls.init(null, new TrustManager[]{new PinnedCertificate(pin)}, null);
            connection = (HttpsURLConnection) new URL("https://" + host + ":8742" + path).openConnection(java.net.Proxy.NO_PROXY);
            connection.setSSLSocketFactory(tls.getSocketFactory());
            connection.setHostnameVerifier((name, session) -> {
                try {
                    return host.equals(name) && matchesPin((X509Certificate) session.getPeerCertificates()[0], pin);
                } catch (Exception error) {
                    return false;
                }
            });
            connection.setInstanceFollowRedirects(false);
            connection.setConnectTimeout(4500);
            connection.setReadTimeout(readTimeout);
            connection.setRequestMethod("POST");
            connection.setRequestProperty("Authorization", "Bearer " + token);
            connection.setRequestProperty("Content-Type", "application/json");
            connection.setDoOutput(true);
            connection.setFixedLengthStreamingMode(payload.length);
            try (OutputStream stream = connection.getOutputStream()) { stream.write(payload); }
            int status = connection.getResponseCode();
            if (status == 401) {
                call.reject("The laptop disconnected this phone. Pair it again.");
                return;
            }
            if (status != 200) {
                String message = "The laptop could not sync this progress. Try again in a moment.";
                if (status == 404 && path.equals("/exercise")) {
                    message = "Start the latest version of Tinkerbean on your laptop to run Python.";
                } else if (connection.getErrorStream() != null) {
                    message = new JSONObject(read(connection.getErrorStream())).optString("detail", message);
                }
                call.reject(message);
                return;
            }
            JSObject result = new JSObject();
            result.put("payload", read(connection.getInputStream()));
            call.resolve(result);
        } catch (SSLHandshakeException error) {
            call.reject("The laptop’s identity changed. Scan its pairing code again.");
        } catch (Exception error) {
            call.reject("Couldn’t reach your laptop. Check that Tinkerbean is running and both devices are on the same Wi-Fi.");
        } finally {
            if (connection != null) connection.disconnect();
        }
    }

    private static String read(InputStream input) throws IOException {
        try (InputStream stream = input; ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[8192];
            int count;
            while ((count = stream.read(buffer)) != -1) {
                if (output.size() + count > MAX_BYTES) throw new IOException("Progress response is too large");
                output.write(buffer, 0, count);
            }
            return output.toString("UTF-8");
        }
    }

    private static boolean matchesPin(X509Certificate certificate, String pin) throws GeneralSecurityException {
        byte[] hash = MessageDigest.getInstance("SHA-256").digest(certificate.getEncoded());
        byte[] expected = new byte[32];
        for (int i = 0; i < expected.length; i++) expected[i] = (byte) Integer.parseInt(pin.substring(i * 2, i * 2 + 2), 16);
        return MessageDigest.isEqual(hash, expected);
    }

    private static class PinnedCertificate implements X509TrustManager {
        private final String pin;
        PinnedCertificate(String pin) { this.pin = pin; }

        public void checkServerTrusted(X509Certificate[] chain, String authType) throws CertificateException {
            if (chain == null || chain.length == 0) throw new CertificateException("Missing paired laptop certificate");
            chain[0].checkValidity();
            try {
                if (!matchesPin(chain[0], pin)) throw new CertificateException("Paired laptop certificate did not match");
            } catch (GeneralSecurityException error) {
                throw new CertificateException(error);
            }
        }

        public void checkClientTrusted(X509Certificate[] chain, String authType) throws CertificateException {
            throw new CertificateException("Client certificates are unsupported");
        }

        public X509Certificate[] getAcceptedIssuers() { return new X509Certificate[0]; }
    }
}
