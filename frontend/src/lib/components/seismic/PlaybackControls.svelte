<script lang="ts">
	import { analysis } from '$lib/state/analysis.svelte';
	import { viewer } from '$lib/state/viewer.svelte';
	import { frameIndex } from '$lib/domain/displacements';

	const th = $derived(analysis.result?.time_history);
	const clock = $derived(viewer.view === 'seismic' && th ? `t = ${th.times[frameIndex(th, viewer.time)].toFixed(2)} s` : '');
</script>

<div class="player">
	<button onclick={() => (viewer.playing = !viewer.playing)}>{viewer.playing ? '⏸ Pausa' : '▶ Play'}</button>
	<select bind:value={viewer.speed} aria-label="Velocidad">
		{#each [0.25, 0.5, 1, 2] as s (s)}<option value={s}>{s}×</option>{/each}
	</select>
	<span class="clock">{clock}</span>
</div>

<style>
	.player { display: flex; align-items: center; gap: 8px; }
	button { padding: 6px 12px; border: 1px solid var(--line); border-radius: 999px; background: #fff; cursor: pointer; min-width: 86px; }
	select { padding: 5px; border: 1px solid var(--line); border-radius: 6px; background: #fff; }
	.clock { color: var(--muted); font-variant-numeric: tabular-nums; min-width: 70px; }
</style>
