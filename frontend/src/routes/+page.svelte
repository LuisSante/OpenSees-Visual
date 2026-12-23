<script lang="ts">
	import { onMount, untrack } from 'svelte';
	import Sidebar from '$lib/components/layout/Sidebar.svelte';
	import StatsBar from '$lib/components/layout/StatsBar.svelte';
	import Toolbar from '$lib/components/layout/Toolbar.svelte';
	import TimeHistoryChart from '$lib/components/seismic/TimeHistoryChart.svelte';
	import StructureViewer from '$lib/components/viewer/StructureViewer.svelte';
	import { analysis } from '$lib/state/analysis.svelte';
	import { building } from '$lib/state/building.svelte';
	import { viewer, type ViewKey } from '$lib/state/viewer.svelte';

	const AUTO_DELAY_MS = 500;
	const analyze = () => analysis.run(building.toRequest());

	onMount(() => {
		const hash = location.hash.slice(1);
		if (hash) viewer.select(hash as ViewKey);
		analysis.loadCatalog();
		return viewer.startClock(() => analysis.result?.time_history?.times.at(-1) ?? null);
	});

	// Análisis automático: cualquier cambio del formulario o de las secciones dispara un análisis tras una pausa.
	$effect(() => {
		JSON.stringify(building.form);
		JSON.stringify(building.overrides);
		// el estado del análisis se lee sin seguimiento: si no, cada resultado dispararía otro análisis
		const first = untrack(() => !analysis.result && !analysis.loading);
		if (!analysis.auto && !first) return;
		const id = setTimeout(() => untrack(analyze), first ? 0 : AUTO_DELAY_MS);
		return () => clearTimeout(id);
	});

	// si el resultado nuevo ya no tiene la vista activa (p. ej. menos modos), volver al modelo
	$effect(() => {
		const r = analysis.result;
		if (!r) return;
		const v = untrack(() => viewer.view);
		const exists = v.startsWith('mode-') ? r.modes.some((m) => `mode-${m.number}` === v) : v !== 'seismic' || !!r.time_history;
		if (!exists) viewer.select('model');
	});
</script>

<div class="app">
	<Sidebar onanalyze={analyze} />
	<main>
		<Toolbar />
		<section class="stage panel">
			<StructureViewer onedit={() => !analysis.auto && analyze()} />
			{#if viewer.view === 'seismic' && analysis.result?.time_history}
				<TimeHistoryChart th={analysis.result.time_history} />
			{/if}
		</section>
		<StatsBar />
	</main>
</div>

<style>
	.app { display: grid; grid-template-columns: var(--sidebar) 1fr; gap: var(--gap); padding: var(--gap); height: 100vh; overflow: hidden; }
	main { display: grid; grid-template-rows: auto 1fr auto; gap: var(--gap); min-width: 0; min-height: 0; }
	.stage { display: flex; flex-direction: column; min-height: 0; overflow: hidden; }
</style>
