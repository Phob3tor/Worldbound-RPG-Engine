import {defineConfig} from 'vite';
import tailwindcss from '@tailwindcss/vite';
export default defineConfig({plugins:[tailwindcss()],build:{rollupOptions:{output:{manualChunks:{charts:['recharts'],react:['react','react-dom']}}}},server:{proxy:{'/api':{target:'http://127.0.0.1:8000',changeOrigin:false}}}})
