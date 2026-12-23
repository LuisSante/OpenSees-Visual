<script lang="ts">
	import DynamicsPanel from '$lib/components/form/DynamicsPanel.svelte';
	import FoundationPanel from '$lib/components/form/FoundationPanel.svelte';
	import GeometryPanel from '$lib/components/form/GeometryPanel.svelte';
	import LoadsPanel from '$lib/components/form/LoadsPanel.svelte';
	import MaterialPanel from '$lib/components/form/MaterialPanel.svelte';
	import { analysis } from '$lib/state/analysis.svelte';

	let { onanalyze }: { onanalyze: () => void } = $props();
	const status = $derived(
		analysis.loading ? 'Analizando…'
		: analysis.error ? 'Revisa los datos'
		: analysis.elapsed !== null ? `Analizado en ${(analysis.elapsed / 1000).toFixed(1)} s`
		: ''
	);
</script>

<aside class="panel">
	<header>
		<h1>OpenSees Visual</h1>
		<p class="eyebrow">Pórtico 2D · concreto · suelo</p>
	</header>

	<form id="building" onsubmit={(e) => { e.preventDefault(); onanalyze(); }} novalidate>
		<GeometryPanel />
		<MaterialPanel />
		<LoadsPanel />
		<FoundationPanel />
		<DynamicsPanel />
	</form>

	<footer>
		{#if analysis.error}<p class="error" role="alert">{analysis.error}</p>{/if}
		<div class="row">
			<label class="auto" title="Recalcular al cambiar cualquier dato">
				<input type="checkbox" bind:checked={analysis.auto} /> Automático
			</label>
			<span class="status" class:busy={analysis.loading}>{status}</span>
		</div>
		<button class="primary" type="submit" form="building" disabled={analysis.loading}>
			{#if analysis.loading}<span class="spinner" aria-hidden="true"></span>{/if}
			{analysis.loading ? 'Analizando' : 'Analizar'}
		</button>
	</footer>
</aside>

<style>
	aside { display: grid; grid-template-rows: auto 1fr auto; min-height: 0; overflow: hidden; }
	header { padding: 12px 16px 11px; border-bottom: 1px solid var(--line); }
	h1 { font-size: 16px; font-weight: 700; margin: 0; letter-spacing: -0.02em; }
	header .eyebrow { margin: 2px 0 0; font-size: 10px; color: var(--subtle); }
	form { overflow-y: auto; min-height: 0; }
	footer { padding: 10px 16px 12px; border-top: 1px solid var(--line); display: grid; gap: 8px; }
	.row { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
	.auto { display: flex; align-items: center; gap: 6px; font-size: 12.5px; color: var(--ink-2); cursor: pointer; }
	.auto input { accent-color: var(--ink); }
	.status { font: 11px var(--font-mono); color: var(--subtle); }
	.status.busy { color: var(--blue); }
	.primary {
		display: flex; align-items: center; justify-content: center; gap: 8px; height: 34px; border: 0;
		border-radius: var(--radius); background: var(--ink); color: #fff; font-weight: 600; font-size: 13px; letter-spacing: 0.02em;
	}
	.primary:hover:not(:disabled) { background: #000; }
	.primary:disabled { opacity: 0.7; }
	.spinner { width: 12px; height: 12px; border: 2px solid #ffffff55; border-top-color: #fff; border-radius: 50%; animation: spin 0.7s linear infinite; }
	@keyframes spin { to { transform: rotate(360deg); } }
	.error { margin: 0; padding: 7px 9px; border-radius: var(--radius-sm); background: var(--fail-soft); color: var(--fail); font-size: 12px; white-space: pre-line; }
</style>
