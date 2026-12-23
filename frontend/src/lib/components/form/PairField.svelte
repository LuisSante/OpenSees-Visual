<script lang="ts">
	let {
		label,
		a = $bindable(),
		b = $bindable(),
		unit = 'm',
		step = 0.05
	}: {
		label: string;
		a: number;
		b: number;
		unit?: string;
		step?: number;
	} = $props();
	const input = 'no-spin w-0 flex-1 bg-transparent text-center text-[13px] outline-none';
</script>

<div class="grid grid-cols-[1fr_128px] items-center gap-2.5">
	<span class="text-[13px] text-ink-2">{label}</span>
	<div class="field-box">
		<input class={input} type="number" bind:value={a} {step} aria-label="{label}: primera dimensión" />
		<span class="text-xs text-ink-faint">×</span>
		<input class={input} type="number" bind:value={b} {step} aria-label="{label}: segunda dimensión" />
		<span class="pr-2 pl-0.5 text-[11.5px] text-ink-faint">{unit}</span>
	</div>
</div>
