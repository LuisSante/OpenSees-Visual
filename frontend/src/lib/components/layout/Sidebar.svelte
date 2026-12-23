<script lang="ts">
	import DynamicsPanel from '$lib/components/form/DynamicsPanel.svelte';
	import FoundationPanel from '$lib/components/form/FoundationPanel.svelte';
	import GeometryPanel from '$lib/components/form/GeometryPanel.svelte';
	import LoadsPanel from '$lib/components/form/LoadsPanel.svelte';
	import MaterialPanel from '$lib/components/form/MaterialPanel.svelte';
	import { analysis } from '$lib/state/analysis.svelte';

	let { onanalyze }: { onanalyze: () => void } = $props();
	const status = $derived(
		analysis.loading
			? 'Analizando…'
			: analysis.error
				? 'Revisa los datos'
				: analysis.elapsed !== null
					? `Analizado en ${(analysis.elapsed / 1000).toFixed(1)} s`
					: ''
	);
</script>

<aside class="grid min-h-0 grid-rows-[auto_1fr_auto] overflow-hidden panel">
	<header class="border-b border-rule px-4 pt-3 pb-[11px]">
		<h1 class="text-base font-bold tracking-[-0.02em]">OpenSees Visual</h1>
		<p class="mt-0.5 eyebrow text-[10px] text-ink-faint">Pórtico 2D · concreto · suelo</p>
	</header>

	<form
		id="building"
		onsubmit={(e) => {
			e.preventDefault();
			onanalyze();
		}}
		novalidate
		class="min-h-0 overflow-y-auto"
	>
		<GeometryPanel />
		<MaterialPanel />
		<LoadsPanel />
		<FoundationPanel />
		<DynamicsPanel />
	</form>

	<footer class="grid gap-2 border-t border-rule px-4 pt-2.5 pb-3">
		{#if analysis.error}<p
				class="rounded bg-red-soft px-[9px] py-[7px] text-xs whitespace-pre-line text-red"
				role="alert"
			>
				{analysis.error}
			</p>{/if}
		<div class="flex items-center justify-between gap-2">
			<label
				class="flex cursor-pointer items-center gap-1.5 text-[12.5px] text-ink-2"
				title="Recalcular al cambiar cualquier dato"
			>
				<input type="checkbox" bind:checked={analysis.auto} class="accent-ink" /> Automático
			</label>
			<span class={['font-mono text-[11px]', analysis.loading ? 'text-blue' : 'text-ink-faint']}>{status}</span>
		</div>
		<button
			class="flex h-[34px] items-center justify-center gap-2 rounded-md bg-ink text-[13px] font-semibold tracking-[0.02em] text-white hover:enabled:bg-black disabled:opacity-70"
			type="submit"
			form="building"
			disabled={analysis.loading}
		>
			{#if analysis.loading}<span
					class="size-3 animate-spin-fast rounded-full border-2 border-white/35 border-t-white"
					aria-hidden="true"
				></span>{/if}
			{analysis.loading ? 'Analizando' : 'Analizar'}
		</button>
	</footer>
</aside>
