import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vitest/config';

const API_TARGET = process.env.API_TARGET ?? 'http://127.0.0.1:8000';

export default defineConfig({
	plugins: [sveltekit()],
	server: {
		port: 5173,
		proxy: { '/api': API_TARGET }
	},
	test: {
		include: ['src/**/*.test.ts'],
		environment: 'node'
	}
});
