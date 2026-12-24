<script lang="ts">
	import { onMount, untrack } from 'svelte';
	import * as Card from '$lib/components/ui/card';
	import Sidebar3D from '$lib/components/layout/Sidebar3D.svelte';
	import StatsBar3D from '$lib/components/layout/StatsBar3D.svelte';
	import Toolbar3D from '$lib/components/layout/Toolbar3D.svelte';
	import TimeHistoryChart3D from '$lib/components/viewer3d/TimeHistoryChart3D.svelte';
	import Viewer3D from '$lib/components/viewer3d/Viewer3D.svelte';
	import { analysis } from '$lib/state/analysis.svelte';
	import { analysis3d } from '$lib/state/analysis3d.svelte';
	import { building3d } from '$lib/state/building3d.svelte';
	import { viewer3d } from '$lib/state/viewer3d.svelte';

	const AUTO_DELAY_MS = 400;
	const analyze = () => analysis3d.run(building3d.toRequest());

	onMount(() => {
		if (!analysis.catalog) analysis.loadCatalog();
	});

	// mismo patrón que la vista 2D: cualquier cambio del formulario dispara un análisis tras una pausa
	$effect(() => {
		JSON.stringify(building3d.form);
		const first = untrack(() => !analysis3d.result && !analysis3d.loading);
		if (!analysis3d.auto && !first) return;
		const id = setTimeout(() => untrack(analyze), first ? 0 : AUTO_DELAY_MS);
		return () => clearTimeout(id);
	});

	// si el resultado nuevo ya no tiene el modo o el sismo activo, volver a la deformada
	$effect(() => {
		const r = analysis3d.result;
		if (!r) return;
		const m = untrack(() => viewer3d.mode);
		const lost = m !== null ? !r.modes.some((x) => x.number === m) : untrack(() => viewer3d.seismic) && !r.time_history;
		if (lost) viewer3d.select('static');
	});
</script>

<svelte:head><title>OpenSees Visual · 3D</title></svelte:head>

<div class="grid h-screen grid-cols-[316px_1fr] gap-2 overflow-hidden p-2">
	<Sidebar3D onanalyze={analyze} />
	<main class="grid min-h-0 min-w-0 grid-rows-[auto_1fr_auto] gap-2">
		<Toolbar3D />
		<Card.Root class="grid min-h-0 grid-rows-[1fr_auto] gap-0 overflow-hidden py-0">
			<Viewer3D />
			{#if viewer3d.seismic && analysis3d.result?.time_history}
				<TimeHistoryChart3D th={analysis3d.result.time_history} />
			{/if}
		</Card.Root>
		<StatsBar3D />
	</main>
</div>
