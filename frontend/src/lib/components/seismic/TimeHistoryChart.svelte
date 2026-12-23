<script lang="ts">
	import { select } from 'd3-selection';
	import type { TimeHistoryOut } from '$lib/api/types';
	import { frameIndex } from '$lib/domain/displacements';
	import { viewer } from '$lib/state/viewer.svelte';
	import PlaybackControls from './PlaybackControls.svelte';
	import { renderTimeHistory, type Series } from '$lib/viz/charts/time-history';
	import { color } from '$lib/viz/style';

	let { th }: { th: TimeHistoryOut } = $props();
	let svg: SVGSVGElement;
	let width = $state(0);
	const HEIGHT = 170;

	const series = $derived<Series[]>([
		{
			key: 'ag',
			label: 'Aceleración del suelo [g]',
			color: color.seismic,
			values: th.ground_acceleration,
			decimals: 3
		},
		{
			key: 'roof',
			label: 'Desplazamiento del techo [mm]',
			color: color.roof,
			values: th.roof_displacement_mm,
			decimals: 1
		}
	]);

	$effect(() => {
		if (!width) return;
		renderTimeHistory(
			select(svg),
			th.times,
			series,
			frameIndex(th, viewer.time),
			{ width, height: HEIGHT },
			(t) => (viewer.time = t)
		);
	});
</script>

<div class="border-t border-rule bg-surface" bind:clientWidth={width}>
	<div class="flex items-center justify-between px-3 pt-2">
		<PlaybackControls /><span class="text-[11.5px] text-ink-faint">Clic en el gráfico para saltar a ese instante</span>
	</div>
	<svg bind:this={svg} {width} height={HEIGHT} aria-label="Historia en el tiempo" class="block"></svg>
</div>
