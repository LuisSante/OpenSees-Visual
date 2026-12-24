<script lang="ts">
	import Pause from '@lucide/svelte/icons/pause';
	import Play from '@lucide/svelte/icons/play';
	import { select } from 'd3-selection';
	import { Badge } from '$lib/components/ui/badge';
	import { Button } from '$lib/components/ui/button';
	import * as ToggleGroup from '$lib/components/ui/toggle-group';
	import type { TimeHistory3D } from '$lib/domain/frame3d';
	import { fixed } from '$lib/domain/format';
	import { viewer3d } from '$lib/state/viewer3d.svelte';
	import { renderTimeHistory, type Series } from '$lib/viz/charts/time-history';
	import { color } from '$lib/viz/style';

	let { th }: { th: TimeHistory3D } = $props();
	let svg: SVGSVGElement;
	let width = $state(0);
	const HEIGHT = 190;
	const speeds = [0.25, 0.5, 1, 2];

	const dir = $derived(th.direction.toUpperCase());
	const series = $derived<Series[]>([
		{
			key: 'ag',
			label: `Aceleración del suelo en ${dir} [g]`,
			color: color.seismic,
			values: th.ground_acceleration,
			decimals: 3
		},
		{
			key: 'roof',
			label: `Desplazamiento del techo en ${dir} [mm]`,
			color: color.roof,
			values: th.roof_displacement_mm,
			decimals: 1
		},
		{ key: 'rot', label: 'Giro del techo [mrad]', color: color.edited, values: th.roof_rotation_mrad, decimals: 3 }
	]);
	const dt = $derived(th.times.length > 1 ? th.times[1] - th.times[0] : 1);
	const cursor = $derived(Math.min(th.times.length - 1, Math.max(0, Math.round(viewer3d.time / dt))));

	$effect(() => {
		if (!width) return;
		renderTimeHistory(select(svg), th.times, series, cursor, { width, height: HEIGHT }, (t) => (viewer3d.time = t));
	});
</script>

<div class="border-t border-rule bg-surface" bind:clientWidth={width}>
	<div class="flex items-center justify-between gap-3 px-3 pt-2">
		<div class="flex items-center gap-2.5">
			<Button
				size="icon-sm"
				class="size-7 rounded-full"
				onclick={() => (viewer3d.playing = !viewer3d.playing)}
				aria-label={viewer3d.playing ? 'Pausar' : 'Reproducir'}
			>
				{#if viewer3d.playing}<Pause class="size-3 fill-current" />{:else}<Play class="size-3 fill-current" />{/if}
			</Button>
			<ToggleGroup.Root
				type="single"
				size="sm"
				spacing={1}
				aria-label="Velocidad"
				bind:value={() => String(viewer3d.speed), (v) => v && (viewer3d.speed = Number(v))}
			>
				{#each speeds as s (s)}
					<ToggleGroup.Item
						value={String(s)}
						class="h-6 min-w-0 px-[7px] font-mono text-[11.5px] text-ink-muted data-[state=on]:text-ink"
					>
						{s}×
					</ToggleGroup.Item>
				{/each}
			</ToggleGroup.Root>
			<Badge variant="outline" class="font-mono">{fixed(th.times[cursor], 2)} s</Badge>
		</div>
		<span class="truncate text-[11.5px] text-ink-muted">
			{th.record_name} · PGA {fixed(th.pga, 2)} g · techo máx {fixed(th.max_roof_displacement_mm, 1)} mm · giro máx
			{fixed(th.max_roof_rotation_mrad, 2)} mrad · clic en el gráfico para saltar
		</span>
	</div>
	<svg bind:this={svg} {width} height={HEIGHT} aria-label="Historia en el tiempo" class="block"></svg>
</div>
