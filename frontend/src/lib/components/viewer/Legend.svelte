<script lang="ts">
	import * as Card from '$lib/components/ui/card';
	import { UTILIZATION_BANDS } from '$lib/viz/style';
	let {
		title,
		utilization = false,
		signs = false
	}: { title: string; utilization?: boolean; signs?: boolean } = $props();
	const signKeys = [
		{ label: 'Positivo', dot: 'bg-blue' },
		{ label: 'Negativo', dot: 'bg-red' }
	];
</script>

<Card.Root
	size="sm"
	class="pointer-events-none absolute top-3 left-3.5 max-w-[calc(100%-140px)] gap-1 bg-card/90 px-2.5 py-[7px]"
>
	<Card.Title class="text-[12.5px] font-semibold">{title}</Card.Title>
	{#if utilization || signs}
		<ul class="flex gap-3 text-[11.5px] text-ink-muted">
			{#if utilization}
				{#each UTILIZATION_BANDS as b (b.label)}
					<li class="flex items-center gap-[5px]">
						<i class="size-2 rounded-full" style:background={b.color}></i>{b.label}
					</li>
				{/each}
			{:else}
				{#each signKeys as k (k.label)}
					<li class="flex items-center gap-[5px]"><i class={['size-2 rounded-full', k.dot]}></i>{k.label}</li>
				{/each}
			{/if}
		</ul>
	{/if}
</Card.Root>
