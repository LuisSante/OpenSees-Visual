<script lang="ts" generics="T extends string">
	let { items, active, onselect }: {
		items: { key: T; label: string }[]; active: T; onselect: (key: T) => void;
	} = $props();
</script>

<div class="tabs" role="tablist">
	{#each items as item (item.key)}
		<button role="tab" aria-selected={item.key === active} class:on={item.key === active} onclick={() => onselect(item.key)}>
			{item.label}
		</button>
	{/each}
</div>

<style>
	.tabs { display: flex; gap: 6px; flex-wrap: wrap; }
	button { padding: 6px 12px; border: 1px solid var(--line); border-radius: 999px; background: #fff; cursor: pointer; font-size: 13px; }
	button.on { background: var(--ink); color: #fff; border-color: var(--ink); }
</style>
