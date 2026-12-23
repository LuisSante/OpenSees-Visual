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
		position: absolute; top: 12px; left: 14px; max-width: calc(100% - 140px); pointer-events: none;
		background: rgba(255, 255, 255, 0.9); border: 1px solid var(--line); border-radius: var(--radius); padding: 7px 10px;
	}
	.title { font-size: 12.5px; font-weight: 600; color: var(--ink); }
	.keys { display: flex; gap: 12px; margin-top: 4px; font-size: 11.5px; color: var(--muted); }
	i { display: inline-block; width: 8px; height: 8px; margin-right: 5px; border-radius: 50%; vertical-align: 0; }
	.pos { background: var(--blue); }
	.neg { background: var(--red); }
</style>
