import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

/** @type {import('@sveltejs/kit').Config} */
export default {
	preprocess: vitePreprocess(),
	compilerOptions: { runes: true },
	kit: {
		// SPA estática: el servidor es FastAPI; build/ se puede servir desde cualquier hosting estático
		adapter: adapter({ fallback: 'index.html' })
	}
};
