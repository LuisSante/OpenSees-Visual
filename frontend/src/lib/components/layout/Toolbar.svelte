<script lang="ts">
	import PlaybackControls from '$lib/components/seismic/PlaybackControls.svelte';
	import Tabs from '$lib/components/ui/Tabs.svelte';
	import { analysis } from '$lib/state/analysis.svelte';
	import { viewer, type ViewKey } from '$lib/state/viewer.svelte';

	const base: { key: ViewKey; label: string }[] = [
		{ key: 'model', label: 'Modelo' },
		{ key: 'deformed', label: 'Deformada' },
		{ key: 'moment', label: 'Momento' },
		{ key: 'shear', label: 'Cortante' },
		{ key: 'axial', label: 'Axial' },
		{ key: 'utilization', label: 'Utilización' }
	];
	const items = $derived([
		...base,
		...(analysis.result?.modes ?? []).map((m) => ({ key: `mode-${m.number}` as ViewKey, label: `Modo ${m.number}` })),
		...(analysis.result?.time_history ? [{ key: 'seismic' as ViewKey, label: '▶ Sismo' }] : [])
	]);
</script>

<div class="toolbar">
	<Tabs {items} active={viewer.view} onselect={(k) => viewer.select(k)} />
	<span class="spacer"></span>
	{#if viewer.animated}<PlaybackControls />{/if}
	<label>Escala <input type="range" min="0.2" max="3" step="0.1" bind:value={viewer.scale} /></label>
</div>

<style>
	.toolbar { display: flex; gap: 10px; padding: 10px 14px; background: var(--panel); border-bottom: 1px solid var(--line); flex-wrap: wrap; align-items: center; }
	.spacer { flex: 1; }
	label { display: flex; gap: 6px; align-items: center; color: var(--muted); font-size: 13px; }
	input[type='range'] { width: 110px; }
</style>
