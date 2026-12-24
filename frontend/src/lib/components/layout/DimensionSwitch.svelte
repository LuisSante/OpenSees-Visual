<script lang="ts">
	import { resolveRoute } from '$app/paths';
	import { page } from '$app/state';

	/** Cambia entre el pórtico plano (2D) y el prototipo espacial (3D). */
	const links = [
		{ href: resolveRoute('/', {}), label: '2D' },
		{ href: resolveRoute('/3d', {}), label: '3D' }
	];
</script>

<nav aria-label="Modelo" class="flex rounded-md bg-muted p-0.5 text-[12px] font-semibold">
	{#each links as l (l.href)}
		<!-- href ya resuelto con resolveRoute (resolve() llega en SvelteKit 2.26) -->
		<!-- eslint-disable svelte/no-navigation-without-resolve -->
		<a
			href={l.href}
			aria-current={page.url.pathname === l.href ? 'page' : undefined}
			class={[
				'rounded-[5px] px-2 py-0.5 transition-colors',
				page.url.pathname === l.href ? 'bg-card text-ink shadow-xs' : 'text-ink-muted hover:text-ink'
			]}
		>
			{l.label}
		</a>
		<!-- eslint-enable svelte/no-navigation-without-resolve -->
	{/each}
</nav>
