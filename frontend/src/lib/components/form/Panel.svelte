<script lang="ts">
	import type { Snippet } from 'svelte';
	let { title, open = true, aside, children }: { title: string; open?: boolean; aside?: string; children: Snippet } = $props();
</script>

<details {open}>
	<summary>
		<span class="title">{title}</span>
		{#if aside}<span class="aside">{aside}</span>{/if}
		<svg class="chev" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4" /></svg>
	</summary>
	<div class="body">{@render children()}</div>
</details>

<style>
	details { border-bottom: 1px solid var(--line); }
	summary {
		display: flex; align-items: center; gap: 8px; list-style: none; cursor: pointer;
		padding: 14px 18px; user-select: none;
	}
	summary::-webkit-details-marker { display: none; }
	summary:hover { background: var(--hover); }
	.title { font-weight: 600; font-size: 13px; letter-spacing: 0.01em; flex: 1; }
	.aside { font-size: 12px; color: var(--muted); }
	.chev { width: 14px; height: 14px; fill: none; stroke: var(--subtle); stroke-width: 1.8; transition: transform 0.15s; }
	details[open] .chev { transform: rotate(180deg); }
	.body { padding: 2px 18px 16px; display: grid; gap: 8px; }
</style>
