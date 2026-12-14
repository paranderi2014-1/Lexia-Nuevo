import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// The sandbox preview reaches the dev server through a proxied host name.
// Only in preview mode (BASE44_PREVIEW_MODE === '1') we allow that host,
// leaving Vite's default host checks untouched everywhere else.
const sandboxDomain = process.env.BASE44_SANDBOX_HOST_DOMAIN;

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 3000,
    strictPort: true,
    ...(process.env.BASE44_PREVIEW_MODE === '1' && sandboxDomain
      ? { allowedHosts: ['localhost', `.${sandboxDomain}`] }
      : {}),
  },
});
