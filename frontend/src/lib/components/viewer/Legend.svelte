<script lang="ts">
	import { UTILIZATION_BANDS } from '$lib/viz/style';
	let { title, utilization = false, signs = false }: { title: string; utilization?: boolean; signs?: boolean } = $props();
</script>

<div class="legend">
	<div class="title">{title}</div>
	{#if utilization}
		<div class="keys">
			{#each UTILIZATION_BANDS as b (b.label)}<span><i style:background={b.color}></i>{b.label}</span>{/each}
		</div>
	{:else if signs}
		<div class="keys">
			<span><i class="pos"></i>Positivo</span><span><i class="neg"></i>Negativo</span>
		</div>
	{/if}
</div>

<style>
	.legend {
		position: absolute; top: 14px; left: 16px; max-width: calc(100% - 140px); pointer-events: none;
		background: rgba(255, 255, 255, 0.92); backdrop-filter: blur(6px); border: 1px solid var(--line);
		border-radius: var(--radius); padding: 8px 12px; box-shadow: var(--shadow-sm);
	}
	.title { font-size: 13px; font-weight: 600; color: var(--ink); }
	.keys { display: flex; gap: 14px; margin-top: 6px; font-size: 12px; color: var(--ink-2); }
	i { display: inline-block; width: 11px; height: 11px; margin-right: 6px; vertical-align: -1px; border-radius: 3px; }
	.pos { background: rgba(37, 99, 235, 0.35); }
	.neg { background: rgba(220, 38, 38, 0.35); }
</style>
