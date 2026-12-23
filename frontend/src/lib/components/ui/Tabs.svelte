<script lang="ts" generics="T extends string">
	let {
		items,
		active,
		onselect,
		label
	}: {
		items: { key: T; label: string }[];
		active: T;
		onselect: (key: T) => void;
		label?: string;
	} = $props();
</script>

<div class="flex items-center gap-2">
	{#if label}<span class="eyebrow text-[10.5px] text-ink-faint">{label}</span>{/if}
	<div class="flex gap-0.5" role="tablist" aria-label={label}>
		{#each items as item (item.key)}
			<button class="chip" role="tab" aria-selected={item.key === active} onclick={() => onselect(item.key)}>
				{item.label}
			</button>
		{/each}
	</div>
</div>
