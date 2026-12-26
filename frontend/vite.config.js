import { defineConfig } from 'vite';
export default defineConfig({server:{proxy:Object.fromEntries(['/notes','/search','/health','/map'].map(path=>[path,'http://127.0.0.1:8002']))}});
