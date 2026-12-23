<script lang="ts">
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

<div class="grid grid-cols-[1fr_128px] items-center gap-2.5">
	<label for={id} title={hint} class="text-[13px] text-ink-2">{label}</label>
	<div class="group field-box">
		<input
			{id}
			type="number"
			bind:value
			{step}
			{min}
			{max}
			class="min-w-0 flex-1 bg-transparent px-2 text-right text-[13px] outline-none [&::-webkit-inner-spin-button]:opacity-0 group-hover:[&::-webkit-inner-spin-button]:opacity-50"
		/>
		{#if unit}<span class="pr-2 pl-0.5 text-[11.5px] whitespace-nowrap text-ink-faint">{unit}</span>{/if}
	</div>
</div>
