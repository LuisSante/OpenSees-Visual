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
	.field { display: grid; gap: 6px; }
	.label { font-size: 13px; color: var(--ink-2); }
	.seg { display: flex; padding: 3px; gap: 3px; background: var(--hover); border-radius: var(--radius-sm); }
	button {
		flex: 1; height: 28px; border: 0; border-radius: 5px; background: transparent; color: var(--muted);
		font-size: 13px; font-weight: 500; transition: background 0.12s, color 0.12s;
	}
	button:hover { color: var(--ink); }
	button.on { background: var(--panel); color: var(--ink); box-shadow: var(--shadow-sm); font-weight: 600; }
</style>
