<script lang="ts">
	import Tabs from '$lib/components/ui/Tabs.svelte';
	import { analysis } from '$lib/state/analysis.svelte';
	import { viewer, type ViewKey } from '$lib/state/viewer.svelte';

	type Item = { key: ViewKey; label: string };
	const model: Item[] = [
		{ key: 'model', label: 'Modelo' },
		{ key: 'deformed', label: 'Deformada' },
		{ key: 'utilization', label: 'Utilización' }
	];
	const forces: Item[] = [
		{ key: 'moment', label: 'Momento' },
		{ key: 'shear', label: 'Cortante' },
		{ key: 'axial', label: 'Axial' }
	];
	const dynamics = $derived<Item[]>([
		...(analysis.result?.modes ?? []).map((m) => ({ key: `mode-${m.number}` as ViewKey, label: `Modo ${m.number}` })),
		...(analysis.result?.time_history ? [{ key: 'seismic' as ViewKey, label: '▶ Sismo' }] : [])
	]);
	const select = (k: ViewKey) => viewer.select(k);
</script>

<div class="toolbar">
	<Tabs label="Modelo" items={model} active={viewer.view} onselect={select} />
	<Tabs label="Esfuerzos" items={forces} active={viewer.view} onselect={select} />
	{#if dynamics.length}<Tabs label="Dinámica" items={dynamics} active={viewer.view} onselect={select} />{/if}
	<span class="spacer"></span>
	<label class="scale">
		<span>Escala</span>
		<input type="range" min="0.2" max="3" step="0.1" bind:value={viewer.scale} />
		<output>{viewer.scale.toFixed(1)}×</output>
	</label>
</div>

<style>
	.toolbar {
		display: flex; gap: 16px; padding: 10px 18px 12px; background: var(--panel); border-bottom: 1px solid var(--line);
		flex-wrap: wrap; align-items: flex-end;
	}
	.spacer { flex: 1; }
	.scale { display: flex; align-items: center; gap: 8px; height: 36px; color: var(--muted); font-size: 12.5px; }
	.scale input { width: 96px; accent-color: var(--accent); }
	output { min-width: 30px; color: var(--ink-2); font-weight: 500; }
</style>
