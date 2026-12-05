import type {CapacitorConfig} from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'app.tinkerbean.companion',
  appName: 'Tinkerbean',
  webDir: 'dist-mobile',
  backgroundColor: '#faf9f5',
  android: {allowMixedContent: false, minWebViewVersion: 117},
  plugins: {SystemBars: {style: 'LIGHT', insetsHandling: 'css', initialViewportFitValueHint: 'cover'}},
  server: {androidScheme: 'https', hostname: 'localhost', errorPath: 'webview-update.html'},
};
export default config;
