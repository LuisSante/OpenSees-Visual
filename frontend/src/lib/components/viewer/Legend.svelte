<script lang="ts">
	import { UTILIZATION_BANDS } from '$lib/viz/style';
	let { title, utilization = false }: { title: string; utilization?: boolean } = $props();
</script>

<div class="legend">
	<div class="title">{title}</div>
	{#if utilization}
		<div class="bands">
			{#each UTILIZATION_BANDS as b (b.label)}<span><i style:background={b.color}></i>{b.label}</span>{/each}
		</div>
	{/if}
</div>

<style>
	.legend { position: absolute; top: 10px; left: 14px; pointer-events: none; }
	.title { font-size: 13px; }
	.bands { display: flex; gap: 14px; margin-top: 6px; font-size: 12px; }
	i { display: inline-block; width: 12px; height: 12px; margin-right: 5px; vertical-align: -2px; border-radius: 2px; }
</style>
