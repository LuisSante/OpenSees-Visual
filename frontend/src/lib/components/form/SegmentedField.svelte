<script lang="ts" generics="T extends string">
	let { label, value = $bindable(), options }: {
		label?: string; value: T; options: { value: T; label: string }[];
	} = $props();
</script>

<div class="field">
	{#if label}<span class="label">{label}</span>{/if}
	<div class="seg" role="radiogroup" aria-label={label}>
		{#each options as o (o.value)}
			<button type="button" role="radio" aria-checked={value === o.value} class:on={value === o.value} onclick={() => (value = o.value)}>
				{o.label}
			</button>
		{/each}
	</div>
</div>

<style>
	.field { display: grid; grid-template-columns: 1fr auto; align-items: center; gap: 10px; }
	.label { font-size: 13px; color: var(--ink-2); }
	.seg { display: flex; gap: 2px; }
	button { height: 26px; padding: 0 9px; border: 0; border-radius: var(--radius-sm); background: transparent; color: var(--muted); font-size: 13px; font-weight: 500; }
	button:hover { color: var(--ink); }
	button.on { background: var(--sunken); color: var(--ink); }
</style>
