<script lang="ts">
	import * as Card from '$lib/components/ui/card';
	import { Separator } from '$lib/components/ui/separator';
	import ViewTabs from './ViewTabs.svelte';
	import { analysis3d } from '$lib/state/analysis3d.svelte';
	import { viewer3d, type View3D } from '$lib/state/viewer3d.svelte';

	type Item = { key: View3D; label: string };
	const MARK = { x: 'X', y: 'Y', torsion: 'θ' } as const;
	const model: Item[] = [
		{ key: 'model', label: 'Modelo' },
		{ key: 'static', label: 'Deformada' }
	];
	const modes = $derived<Item[]>(
		(analysis3d.result?.modes ?? []).map((m) => ({
			key: `mode-${m.number}` as View3D,
			label: `${m.number} · ${MARK[m.dominant]}`
		}))
	);
	const dynamic = $derived<Item[]>(analysis3d.result?.time_history ? [{ key: 'seismic', label: '▶ Sismo' }] : []);
	const select = (k: View3D) => viewer3d.select(k);
</script>

<Card.Root class="flex-row flex-wrap items-center gap-4 px-3 py-[7px]">
	<ViewTabs label="Estático" items={model} active={viewer3d.view} onselect={select} />
	{#if modes.length}
		<Separator orientation="vertical" class="h-5 self-center" />
		<ViewTabs label="Modos" items={modes} active={viewer3d.view} onselect={select} />
	{/if}
	{#if dynamic.length}
		<Separator orientation="vertical" class="h-5 self-center" />
		<ViewTabs label="Dinámica" items={dynamic} active={viewer3d.view} onselect={select} />
	{/if}
</Card.Root>
