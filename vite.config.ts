import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { '@': new URL('./src', import.meta.url).pathname } },
  // Art sources and raw downloads change constantly while agents work; only the app should trigger reloads.
  server: { watch: { ignored: ['**/blender/**', '**/research/**', '**/data/raw/**', '**/data/geo/**', '**/shots/**'] } },
  build: { chunkSizeWarningLimit: 2000 },
});
