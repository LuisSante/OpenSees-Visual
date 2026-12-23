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

<aside>
	<header>
		<svg class="logo" viewBox="0 0 32 32" aria-hidden="true">
			<rect width="32" height="32" rx="8" fill="var(--accent)" />
			<path d="M8 25V9h16v16M8 17h16M16 9v16" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
		</svg>
		<div>
			<h1>OpenSees Visual</h1>
			<p>Pórtico 2D de concreto sobre suelo</p>
		</div>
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
	aside { display: grid; grid-template-rows: auto 1fr auto; min-height: 0; background: var(--panel); border-right: 1px solid var(--line); }
	header { display: flex; align-items: center; gap: 12px; padding: 18px; border-bottom: 1px solid var(--line); }
	.logo { width: 34px; height: 34px; flex: none; }
	h1 { font-size: 16px; font-weight: 700; margin: 0; letter-spacing: -0.01em; }
	header p { color: var(--muted); font-size: 12px; margin: 1px 0 0; }
	form { overflow-y: auto; min-height: 0; }
	footer { padding: 12px 18px 16px; border-top: 1px solid var(--line); display: grid; gap: 10px; background: var(--panel); }
	.row { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
	.auto { display: flex; align-items: center; gap: 6px; font-size: 12.5px; color: var(--ink-2); cursor: pointer; }
	.auto input { accent-color: var(--accent); }
	.status { font-size: 12px; color: var(--muted); }
	.status.busy { color: var(--accent); }
	.primary {
		display: flex; align-items: center; justify-content: center; gap: 8px; height: 40px; border: 0;
		border-radius: var(--radius-sm); background: var(--accent); color: #fff; font-weight: 600; letter-spacing: 0.01em;
		transition: background 0.12s;
	}
	.primary:hover:not(:disabled) { background: var(--accent-hover); }
	.primary:disabled { opacity: 0.75; }
	.spinner { width: 14px; height: 14px; border: 2px solid #ffffff66; border-top-color: #fff; border-radius: 50%; animation: spin 0.7s linear infinite; }
	@keyframes spin { to { transform: rotate(360deg); } }
	.error {
		margin: 0; padding: 8px 10px; border-radius: var(--radius-sm); background: var(--fail-soft); color: var(--fail);
		font-size: 12.5px; white-space: pre-line;
	}
</style>
