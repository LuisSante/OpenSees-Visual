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

<div class="toolbar panel">
	<Tabs label="Modelo" items={model} active={viewer.view} onselect={select} />
	<Tabs label="Esfuerzos" items={forces} active={viewer.view} onselect={select} />
	{#if dynamics.length}<Tabs label="Dinámica" items={dynamics} active={viewer.view} onselect={select} />{/if}
</div>

<style>
	.toolbar { display: flex; gap: 22px; padding: 7px 12px; flex-wrap: wrap; align-items: center; }
</style>
