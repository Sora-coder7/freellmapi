import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { fileURLToPath } from 'url'
import { dirname, resolve } from 'path'

const __filename = fileURLToPath(import.meta.url)
const __dirname = dirname(__filename)

export default defineConfig(({ mode }) => {
  const env = mode === 'production' ? 'production' : 'development'

  return {
    plugins: [react(), tailwindcss()],
    base: process.env.VITE_BASE ?? '/',
    envDir: __dirname,
    define: {
      __SERVER_PORT__: JSON.stringify(String(process.env.PORT ?? 3001)),
    },
    resolve: {
      alias: {
        '@': resolve(__dirname, './src'),
      },
    },
    server: {
      proxy: {
        '/api': `http://127.0.0.1:${process.env.PORT ?? 3001}`,
        '/v1': `http://127.0.0.1:${process.env.PORT ?? 3001}`,
      },
    },
    build: {
      assetsDir: 'assets',
      outDir: 'dist',
      emptyOutDir: true,
      rollupOptions: {
        output: {
          assetFileNames: (assetInfo) => {
            const name = assetInfo.name || ''
            if (name.endsWith('.svg')) return 'assets/icons/[name][extname]'
            if (name.endsWith('.js')) return 'assets/js/[name][extname]'
            if (name.endsWith('.css')) return 'assets/css/[name][extname]'
            return 'assets/[name][extname]'
          },
        },
      },
    },
    ...(env === 'production'
      ? {
          manifest: {
            name: 'Task Manager',
            short_name: 'TaskManager',
            description: 'Premium Task Manager with spreadsheet-inspired productivity tracking',
            theme_color: '#88B09A',
            background_color: '#FAF9F6',
            display: 'standalone',
            orientation: 'portrait',
            display_standalone: true,
            icons: [
              {
                src: '/icons/icon-192x192.png',
                sizes: '192x192',
                type: 'image/png',
              },
              {
                src: '/icons/icon-512x512.png',
                sizes: '512x512',
                type: 'image/png',
              },
            ],
          },
        }
      : {})
  }
})