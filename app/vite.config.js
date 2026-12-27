import { defineConfig } from 'vite';
// base './' so the same build runs inside the app and in a folder on the website
export default defineConfig({ base: './', build: { target: 'es2022', assetsInlineLimit: 0 } });
