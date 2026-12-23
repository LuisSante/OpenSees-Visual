<script lang="ts">
	import { UTILIZATION_BANDS } from '$lib/viz/style';
	let {
		title,
		utilization = false,
		signs = false
	}: { title: string; utilization?: boolean; signs?: boolean } = $props();
</script>

<div
	class="pointer-events-none absolute top-3 left-3.5 max-w-[calc(100%-140px)] rounded-md border border-rule bg-white/90 px-2.5 py-[7px]"
>
	<div class="text-[12.5px] font-semibold">{title}</div>
	{#if utilization}
		<div class="mt-1 flex gap-3 text-[11.5px] text-ink-muted">
			{#each UTILIZATION_BANDS as b (b.label)}<span>
					<i class="mr-[5px] inline-block size-2 rounded-full" style:background={b.color}></i>{b.label}
				</span>{/each}
		</div>
	{:else if signs}
		<div class="mt-1 flex gap-3 text-[11.5px] text-ink-muted">
			<span><i class="mr-[5px] inline-block size-2 rounded-full bg-blue"></i>Positivo</span><span>
				<i class="mr-[5px] inline-block size-2 rounded-full bg-red"></i>Negativo
			</span>
		</div>
	{/if}
</div>
