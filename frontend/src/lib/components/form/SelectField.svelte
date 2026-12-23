<script lang="ts" generics="T extends string">
	import * as Field from '$lib/components/ui/field';
	import * as Select from '$lib/components/ui/select';

	let {
		label,
		value = $bindable(),
		options
	}: {
		label: string;
		value: T;
		options: { value: T; label: string }[];
	} = $props();
	const id = `s-${Math.random().toString(36).slice(2, 9)}`;
	const selected = $derived(options.find((o) => o.value === value)?.label ?? '');
</script>

<Field.Field orientation="horizontal" class="gap-2.5">
	<Field.Label for={id} class="text-[13px] font-normal text-ink-2">{label}</Field.Label>
	<Select.Root type="single" bind:value={() => value, (v) => v && (value = v as T)}>
		<Select.Trigger {id} size="sm" class="h-8 w-[9.5rem] flex-none text-[13px] shadow-none">
			<span class="truncate">{selected}</span>
		</Select.Trigger>
		<Select.Content>
			{#each options as o (o.value)}
				<Select.Item value={o.value} label={o.label} class="text-[13px]">{o.label}</Select.Item>
			{/each}
		</Select.Content>
	</Select.Root>
</Field.Field>
