import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { fileURLToPath, URL } from 'node:url';

// The sandbox preview reaches the dev server through a proxied host name.
// Only in preview mode (BASE44_PREVIEW_MODE === '1') we allow that host,
// leaving Vite's default host checks untouched everywhere else.
const sandboxDomain = process.env.BASE44_SANDBOX_HOST_DOMAIN;

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    host: '0.0.0.0',
    port: 3000,
    strictPort: true,
    // El cliente llama a /api en el mismo origen y el servidor de desarrollo lo
    // reenvía al núcleo multiagente (NUCLEO_API_INTERNAL). En producción se usa
    // VITE_API_URL con la URL pública del servicio.
    proxy: {
      '/api': {
        target: process.env.NUCLEO_API_INTERNAL || 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
    ...(process.env.BASE44_PREVIEW_MODE === '1' && sandboxDomain
      ? { allowedHosts: ['localhost', `.${sandboxDomain}`] }
      : {}),
  },
});
