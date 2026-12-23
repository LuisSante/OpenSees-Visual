<script lang="ts">
	import type { Snippet } from 'svelte';
	let { title, open = true, children }: { title: string; open?: boolean; children: Snippet } = $props();
</script>

<details {open}>
	<summary>{title}</summary>
	<div class="body">{@render children()}</div>
</details>

<style>
	details { border: 1px solid var(--line); border-radius: var(--radius); margin-bottom: 10px; padding: 0 10px; }
	summary { cursor: pointer; font-size: 12px; font-weight: 600; color: var(--muted); padding: 8px 0; text-transform: uppercase; letter-spacing: 0.03em; }
	.body { padding-bottom: 6px; }
</style>
