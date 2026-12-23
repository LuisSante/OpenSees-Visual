<script lang="ts">
	import { frameIndex } from '$lib/domain/displacements';
	import { analysis } from '$lib/state/analysis.svelte';
	import { viewer } from '$lib/state/viewer.svelte';

	const th = $derived(analysis.result?.time_history);
	const clock = $derived(viewer.view === 'seismic' && th ? `${th.times[frameIndex(th, viewer.time)].toFixed(2)} s` : '');
	const speeds = [0.25, 0.5, 1, 2];
</script>

<div class="player">
	<button class="play" onclick={() => (viewer.playing = !viewer.playing)} aria-label={viewer.playing ? 'Pausar' : 'Reproducir'}>
		{#if viewer.playing}
			<svg viewBox="0 0 16 16"><rect x="4" y="3" width="3" height="10" rx="1" /><rect x="9" y="3" width="3" height="10" rx="1" /></svg>
		{:else}
			<svg viewBox="0 0 16 16"><path d="M5 3l8 5-8 5z" /></svg>
		{/if}
	</button>
	<div class="speeds" role="radiogroup" aria-label="Velocidad">
		{#each speeds as s (s)}
			<button role="radio" aria-checked={viewer.speed === s} class:on={viewer.speed === s} onclick={() => (viewer.speed = s)}>{s}×</button>
		{/each}
	</div>
	{#if clock}<span class="clock">{clock}</span>{/if}
</div>

<style>
	.player { display: flex; align-items: center; gap: 10px; }
	.play { width: 28px; height: 28px; display: grid; place-items: center; border: 0; border-radius: 50%; background: var(--ink); }
	.play svg { width: 12px; height: 12px; fill: #fff; }
	.speeds { display: flex; gap: 2px; }
	.speeds button { height: 24px; padding: 0 7px; border: 0; border-radius: var(--radius-sm); background: transparent; color: var(--muted); font: 500 11.5px var(--font-mono); }
	.speeds button:hover { color: var(--ink); }
	.speeds button.on { background: var(--sunken); color: var(--ink); }
	.clock { min-width: 62px; font: 600 12.5px var(--font-mono); color: var(--ink); }
</style>
