<script lang="ts">
	import type { Snippet } from 'svelte';
	let {
		title,
		open = true,
		aside,
		children
	}: { title: string; open?: boolean; aside?: string; children: Snippet } = $props();
</script>

<details {open} class="group border-b border-rule last:border-b-0">
	<summary
		class="flex cursor-pointer list-none items-baseline gap-2.5 px-4 pt-3 pb-2.5 select-none [&::-webkit-details-marker]:hidden"
	>
		<span class="eyebrow">{title}</span>
		<span class="flex-1 truncate text-xs text-ink-muted">{aside ?? ''}</span>
		<svg
			class="size-3 self-center fill-none stroke-ink-faint stroke-[1.8] transition-transform group-open:rotate-180 group-hover:stroke-ink"
			viewBox="0 0 16 16"
			aria-hidden="true"
		>
			<path d="M4 6l4 4 4-4" />
		</svg>
	</summary>
	<div class="grid gap-[7px] px-4 pb-3.5">{@render children()}</div>
</details>
