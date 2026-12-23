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
	.player { display: flex; align-items: center; gap: 8px; height: 36px; }
	.play { width: 34px; height: 34px; display: grid; place-items: center; border: 0; border-radius: 50%; background: var(--ink); }
	.play svg { width: 14px; height: 14px; fill: #fff; }
	.speeds { display: flex; padding: 3px; gap: 2px; background: var(--hover); border-radius: var(--radius-sm); }
	.speeds button { height: 26px; padding: 0 8px; border: 0; border-radius: 5px; background: transparent; color: var(--muted); font-size: 12px; font-weight: 500; }
	.speeds button.on { background: var(--panel); color: var(--ink); box-shadow: var(--shadow-sm); }
	.clock { min-width: 58px; font-weight: 600; font-size: 13px; color: var(--ink-2); }
</style>
