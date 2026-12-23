<script lang="ts">
	import DynamicsPanel from '$lib/components/form/DynamicsPanel.svelte';
	import FoundationPanel from '$lib/components/form/FoundationPanel.svelte';
	import GeometryPanel from '$lib/components/form/GeometryPanel.svelte';
	import LoadsPanel from '$lib/components/form/LoadsPanel.svelte';
	import MaterialPanel from '$lib/components/form/MaterialPanel.svelte';
	import { analysis } from '$lib/state/analysis.svelte';

	let { onanalyze }: { onanalyze: () => void } = $props();
</script>

<aside>
	<header>
		<h1>OpenSees Visual</h1>
		<p>Pórtico 2D de concreto sobre suelo</p>
	</header>
	<form onsubmit={(e) => { e.preventDefault(); onanalyze(); }} novalidate>
		<GeometryPanel />
		<MaterialPanel />
		<LoadsPanel />
		<FoundationPanel />
		<DynamicsPanel />
		<button class="primary" type="submit" disabled={analysis.loading}>
			{analysis.loading ? 'Analizando…' : 'Analizar'}
		</button>
		{#if analysis.error}<p class="error" role="alert">{analysis.error}</p>{/if}
	</form>
</aside>

<style>
	aside { background: var(--panel); border-right: 1px solid var(--line); padding: 14px; overflow-y: auto; }
	h1 { font-size: 16px; margin: 0; }
	header p { color: var(--muted); font-size: 12px; margin: 2px 0 12px; }
	.primary { width: 100%; padding: 9px; border: 0; border-radius: var(--radius); background: var(--accent); color: #fff; font-weight: 600; cursor: pointer; }
	.primary:disabled { opacity: 0.6; cursor: wait; }
	.error { color: var(--fail); font-size: 13px; white-space: pre-line; }
</style>
