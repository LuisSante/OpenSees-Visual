<script lang="ts">
	import * as Field from '$lib/components/ui/field';
	import * as InputGroup from '$lib/components/ui/input-group';

	let {
		label,
		a = $bindable(),
		b = $bindable(),
		unit = 'm',
		step = 0.05
	}: { label: string; a: number; b: number; unit?: string; step?: number } = $props();
	const id = `p-${Math.random().toString(36).slice(2, 9)}`;
	const input = 'no-spin px-1 text-center text-[13px] md:text-[13px]';
</script>

<Field.Field orientation="horizontal" class="gap-2.5">
	<Field.Label for={id} class="text-[13px] font-normal text-ink-2">{label}</Field.Label>
	<InputGroup.Root class="h-8 w-32 flex-none shadow-none">
		<InputGroup.Input {id} class={input} type="number" bind:value={a} {step} aria-label="{label}: primera dimensión" />
		<span class="text-xs text-ink-faint" aria-hidden="true">×</span>
		<InputGroup.Input class={input} type="number" bind:value={b} {step} aria-label="{label}: segunda dimensión" />
		<InputGroup.Addon align="inline-end">
			<InputGroup.Text class="text-[11.5px] font-normal text-ink-faint">{unit}</InputGroup.Text>
		</InputGroup.Addon>
	</InputGroup.Root>
</Field.Field>
