<script lang="ts">
	import * as Card from '$lib/components/ui/card';
	import { Separator } from '$lib/components/ui/separator';
	import ViewTabs from './ViewTabs.svelte';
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

<Card.Root class="flex-row flex-wrap items-center gap-4 px-3 py-[7px]">
	<ViewTabs label="Modelo" items={model} active={viewer.view} onselect={select} />
	<Separator orientation="vertical" class="h-5 self-center" />
	<ViewTabs label="Esfuerzos" items={forces} active={viewer.view} onselect={select} />
	{#if dynamics.length}
		<Separator orientation="vertical" class="h-5 self-center" />
		<ViewTabs label="Dinámica" items={dynamics} active={viewer.view} onselect={select} />
	{/if}
</Card.Root>
