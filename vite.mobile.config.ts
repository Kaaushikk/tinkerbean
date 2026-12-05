import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  root: 'mobile',
  publicDir: '../public',
  plugins: [react()],
  server: {host: '127.0.0.1', port: 5174, strictPort: true},
  preview: {host: '127.0.0.1', port: 8751, strictPort: true},
  build: {outDir: '../dist-mobile', emptyOutDir: true},
});
