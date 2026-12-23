<script lang="ts" generics="T extends string">
	let { items, active, onselect, label }: {
		items: { key: T; label: string }[]; active: T; onselect: (key: T) => void; label?: string;
	} = $props();
</script>

<div class="group">
	{#if label}<span class="label">{label}</span>{/if}
	<div class="seg" role="tablist" aria-label={label}>
		{#each items as item (item.key)}
			<button role="tab" aria-selected={item.key === active} class:on={item.key === active} onclick={() => onselect(item.key)}>
				{item.label}
			</button>
		{/each}
	</div>
</div>

<style>
	.group { display: flex; align-items: center; gap: 8px; }
	.label { font-size: 10.5px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: var(--subtle); }
	.seg { display: flex; gap: 2px; }
	button {
		height: 26px; padding: 0 9px; border: 0; border-radius: var(--radius-sm); background: transparent; color: var(--muted);
		font-size: 13px; font-weight: 500; white-space: nowrap; transition: background 0.12s, color 0.12s;
	}
	button:hover { color: var(--ink); }
	button.on { background: var(--sunken); color: var(--ink); }
</style>
