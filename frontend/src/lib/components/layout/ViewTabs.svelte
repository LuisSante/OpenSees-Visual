<script lang="ts" generics="T extends string">
	import * as ToggleGroup from '$lib/components/ui/toggle-group';

	/**
	 * Un grupo de vistas con su etiqueta. Varios grupos comparten la misma vista activa:
	 * este grupo solo marca un botón si la vista activa le pertenece.
	 */
	let {
		items,
		active,
		onselect,
		label
	}: {
		items: { key: T; label: string }[];
		active: T;
		onselect: (key: T) => void;
		label: string;
	} = $props();
	const value = $derived(items.some((i) => i.key === active) ? active : '');
</script>

<div class="flex items-center gap-2">
	<span class="eyebrow text-[10.5px] text-ink-faint">{label}</span>
	<ToggleGroup.Root
		type="single"
		size="sm"
		spacing={1}
		aria-label={label}
		bind:value={() => value, (v) => v && onselect(v as T)}
	>
		{#each items as item (item.key)}
			<ToggleGroup.Item value={item.key} class="h-[26px] px-[9px] text-[13px] text-ink-muted data-[state=on]:text-ink">
				{item.label}
			</ToggleGroup.Item>
		{/each}
	</ToggleGroup.Root>
</div>
