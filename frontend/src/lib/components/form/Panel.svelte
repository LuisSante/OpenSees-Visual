<script lang="ts">
	import type { Snippet } from 'svelte';
	import * as Accordion from '$lib/components/ui/accordion';

	/** Sección plegable de la barra lateral. Debe ir dentro de un Accordion.Root (ver Sidebar). */
	let { value, title, aside, children }: { value: string; title: string; aside?: string; children: Snippet } = $props();
</script>

<Accordion.Item {value} class="border-b border-border last:border-b-0">
	<Accordion.Trigger class="items-baseline gap-2.5 rounded-none px-4 pt-3 pb-2.5 hover:no-underline">
		<span class="flex min-w-0 flex-1 items-baseline gap-2.5">
			<span class="eyebrow whitespace-nowrap">{title}</span>
			<span class="truncate text-xs font-normal text-muted-foreground">{aside ?? ''}</span>
		</span>
	</Accordion.Trigger>
	<Accordion.Content class="grid gap-2 px-4 pb-3.5">
		{@render children()}
	</Accordion.Content>
</Accordion.Item>
