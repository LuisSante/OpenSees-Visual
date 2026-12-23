<script lang="ts" generics="T extends string">
	let {
		label,
		value = $bindable(),
		options
	}: {
		label?: string;
		value: T;
		options: { value: T; label: string }[];
	} = $props();
</script>

<div class="grid grid-cols-[1fr_auto] items-center gap-2.5">
	{#if label}<span class="text-[13px] text-ink-2">{label}</span>{/if}
	<div class="flex gap-0.5" role="radiogroup" aria-label={label}>
		{#each options as o (o.value)}
			<button
				type="button"
				class="chip"
				role="radio"
				aria-checked={value === o.value}
				onclick={() => (value = o.value)}
			>
				{o.label}
			</button>
		{/each}
	</div>
</div>
