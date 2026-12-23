<script lang="ts">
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
	<button
		class="grid size-7 place-items-center rounded-full bg-ink"
		onclick={() => (viewer.playing = !viewer.playing)}
		aria-label={viewer.playing ? 'Pausar' : 'Reproducir'}
	>
		{#if viewer.playing}
			<svg class="size-3 fill-white" viewBox="0 0 16 16">
				<rect x="4" y="3" width="3" height="10" rx="1" /><rect x="9" y="3" width="3" height="10" rx="1" />
			</svg>
		{:else}
			<svg class="size-3 fill-white" viewBox="0 0 16 16"><path d="M5 3l8 5-8 5z" /></svg>
		{/if}
	</button>
	<div class="flex gap-0.5" role="radiogroup" aria-label="Velocidad">
		{#each speeds as s (s)}
			<button
				role="radio"
				aria-checked={viewer.speed === s}
				class="chip h-6 px-[7px] font-mono text-[11.5px]"
				onclick={() => (viewer.speed = s)}
			>
				{s}×
			</button>
		{/each}
	</div>
	{#if clock}<span class="min-w-[62px] font-mono text-[12.5px] font-semibold">{clock}</span>{/if}
</div>
