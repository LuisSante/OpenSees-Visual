<script lang="ts">
	import * as Field from '$lib/components/ui/field';
	import * as InputGroup from '$lib/components/ui/input-group';

	let {
		label,
		value = $bindable(),
		unit = '',
		step = 1,
		min,
		max,
		hint = ''
	}: {
		label: string;
		value: number;
		unit?: string;
		step?: number;
		min?: number;
		max?: number;
		hint?: string;
	} = $props();
	const id = `f-${Math.random().toString(36).slice(2, 9)}`;
</script>

<Field.Field orientation="horizontal" class="gap-2.5">
	<Field.Label for={id} title={hint} class="text-[13px] font-normal text-ink-2">{label}</Field.Label>
	<InputGroup.Root class="h-8 w-32 flex-none shadow-none">
		<InputGroup.Input
			{id}
			type="number"
			bind:value
			{step}
			{min}
			{max}
			class="px-2 text-right text-[13px] md:text-[13px] [&::-webkit-inner-spin-button]:opacity-0 hover:[&::-webkit-inner-spin-button]:opacity-50"
		/>
		{#if unit}
			<InputGroup.Addon align="inline-end">
				<InputGroup.Text class="text-[11.5px] font-normal text-ink-faint">{unit}</InputGroup.Text>
			</InputGroup.Addon>
		{/if}
	</InputGroup.Root>
</Field.Field>
