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
	.group { display: flex; flex-direction: column; gap: 4px; }
	.label { font-size: 10.5px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: var(--subtle); padding-left: 2px; }
	.seg { display: flex; padding: 3px; gap: 2px; background: var(--hover); border-radius: var(--radius-sm); }
	button {
		height: 30px; padding: 0 12px; border: 0; border-radius: 5px; background: transparent; color: var(--muted);
		font-size: 13px; font-weight: 500; white-space: nowrap; transition: background 0.12s, color 0.12s;
	}
	button:hover { color: var(--ink); }
	button.on { background: var(--panel); color: var(--ink); font-weight: 600; box-shadow: var(--shadow-sm); }
</style>
