<script lang="ts" generics="T extends string">
	import * as Field from '$lib/components/ui/field';
	import * as ToggleGroup from '$lib/components/ui/toggle-group';

	let {
		label,
		value = $bindable(),
		options
	}: {
		label: string;
		value: T;
		options: { value: T; label: string }[];
	} = $props();
</script>

<Field.Field orientation="horizontal" class="gap-2.5">
	<Field.Label class="text-[13px] font-normal whitespace-nowrap text-ink-2">{label}</Field.Label>
	<!-- el setter ignora el valor vacío: en un grupo "single" volver a pulsar la opción activa la deseleccionaría -->
	<ToggleGroup.Root
		type="single"
		size="sm"
		spacing={1}
		aria-label={label}
		class="flex-none"
		bind:value={() => value, (v) => v && (value = v as T)}
	>
		{#each options as o (o.value)}
			<ToggleGroup.Item value={o.value} class="h-7 px-2 text-[13px] text-ink-muted data-[state=on]:text-ink">
				{o.label}
			</ToggleGroup.Item>
		{/each}
	</ToggleGroup.Root>
</Field.Field>
