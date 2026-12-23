<script lang="ts">
	import type { Snippet } from 'svelte';
	let { title, open = true, aside, children }: { title: string; open?: boolean; aside?: string; children: Snippet } = $props();
</script>

<details {open}>
	<summary>
		<span class="title">{title}</span>
		<span class="aside">{aside ?? ''}</span>
		<svg class="chev" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4" /></svg>
	</summary>
	<div class="body">{@render children()}</div>
</details>

<style>
	details { border-bottom: 1px solid var(--line); }
	details:last-child { border-bottom: 0; }
	summary { display: flex; align-items: baseline; gap: 10px; list-style: none; cursor: pointer; padding: 12px 16px 10px; user-select: none; }
	summary::-webkit-details-marker { display: none; }
	.title { font-size: 11.5px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; }
	.aside { flex: 1; font-size: 12px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.chev { width: 12px; height: 12px; align-self: center; fill: none; stroke: var(--subtle); stroke-width: 1.8; transition: transform 0.15s; }
	summary:hover .chev { stroke: var(--ink); }
	details[open] .chev { transform: rotate(180deg); }
	.body { padding: 0 16px 14px; display: grid; gap: 7px; }
</style>
