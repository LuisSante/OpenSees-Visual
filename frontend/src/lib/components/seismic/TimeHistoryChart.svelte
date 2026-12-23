<script lang="ts">
	import { select } from 'd3-selection';
	import type { TimeHistoryOut } from '$lib/api/types';
	import { frameIndex } from '$lib/domain/displacements';
	import { viewer } from '$lib/state/viewer.svelte';
	import { renderTimeHistory, type Series } from '$lib/viz/charts/time-history';

	let { th }: { th: TimeHistoryOut } = $props();
	let svg: SVGSVGElement;
	let width = $state(0);
	const HEIGHT = 170;

	const series = $derived<Series[]>([
		{ key: 'ag', label: 'Aceleración del suelo [g]', color: '#b54708', values: th.ground_acceleration, decimals: 3 },
		{ key: 'roof', label: 'Desplazamiento del techo [mm]', color: '#2563eb', values: th.roof_displacement_mm, decimals: 1 }
	]);

	$effect(() => {
		if (!width) return;
		renderTimeHistory(select(svg), th.times, series, frameIndex(th, viewer.time), { width, height: HEIGHT }, (t) => (viewer.time = t));
	});
</script>

<div class="chart" bind:clientWidth={width}>
	<svg bind:this={svg} {width} height={HEIGHT} aria-label="Historia en el tiempo"></svg>
</div>

<style>
	.chart { border-top: 1px solid var(--line); background: var(--bg); }
	svg { display: block; }
</style>
