<script lang="ts">
	import Pause from '@lucide/svelte/icons/pause';
	import Play from '@lucide/svelte/icons/play';
	import { Badge } from '$lib/components/ui/badge';
	import { Button } from '$lib/components/ui/button';
	import * as ToggleGroup from '$lib/components/ui/toggle-group';
	import { frameIndex } from '$lib/domain/displacements';
	import { analysis } from '$lib/state/analysis.svelte';
	import { viewer } from '$lib/state/viewer.svelte';

	const th = $derived(analysis.result?.time_history);
	const clock = $derived(
		viewer.view === 'seismic' && th ? `${th.times[frameIndex(th, viewer.time)].toFixed(2)} s` : ''
	);
	const speeds = [0.25, 0.5, 1, 2];
</script>

<div class="flex items-center gap-2.5">
	<Button
		size="icon-sm"
		class="size-7 rounded-full"
		onclick={() => (viewer.playing = !viewer.playing)}
		aria-label={viewer.playing ? 'Pausar' : 'Reproducir'}
	>
		{#if viewer.playing}<Pause class="size-3 fill-current" />{:else}<Play class="size-3 fill-current" />{/if}
	</Button>
	<ToggleGroup.Root
		type="single"
		size="sm"
		spacing={1}
		aria-label="Velocidad"
		bind:value={() => String(viewer.speed), (v) => v && (viewer.speed = Number(v))}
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
	{#if clock}
		<Badge variant="outline" class="min-w-[62px] justify-center font-mono text-[12px] font-semibold">{clock}</Badge>
	{/if}
</div>
