<script lang="ts">
	import { Badge } from '$lib/components/ui/badge';
	import * as Card from '$lib/components/ui/card';
	import * as Table from '$lib/components/ui/table';
	import type { MemberOut } from '$lib/api/types';
	import { fixed, pct, sectionLabel } from '$lib/domain/format';
	import type { ElementGeom } from '$lib/domain/geometry';

	let { el, member, x, y }: { el: ElementGeom; member: MemberOut; x: number; y: number } = $props();
	const f = $derived(member.forces);
	const rows = $derived([
		['N [kN]', -f[0], f[3]],
		['V [kN]', f[1], -f[4]],
		['M [kN·m]', -f[2], f[5]]
	] as const);
</script>

<Card.Root
	size="sm"
	class="pointer-events-none absolute z-2 gap-1.5 border-rule-strong px-[11px] py-[9px] text-xs whitespace-nowrap shadow-lg"
	style="left: {x + 14}px; top: {y + 14}px"
>
	<div class="flex items-center gap-2">
		<Card.Title class="eyebrow">{el.kind === 'beam' ? 'Viga' : 'Columna'} {el.id}</Card.Title>
		{#if el.overridden}<Badge class="h-4 bg-mauve px-1.5 text-[10px] text-white">editada</Badge>{/if}
	</div>
	<Card.Description class="text-[11.5px]">
		piso {el.story} · <span class="font-mono">{sectionLabel(el.b, el.h)}</span> cm
	</Card.Description>
	<Table.Root class="font-mono text-[11px]">
		<Table.Header>
			<Table.Row class="hover:bg-transparent">
				<Table.Head class="h-auto px-0 pb-0.5"></Table.Head>
				<Table.Head class="h-auto pr-0 pb-0.5 pl-3.5 text-right font-medium text-ink-faint">nudo i</Table.Head>
				<Table.Head class="h-auto pr-0 pb-0.5 pl-3.5 text-right font-medium text-ink-faint">nudo j</Table.Head>
			</Table.Row>
		</Table.Header>
		<Table.Body>
			{#each rows as [k, a, b] (k)}
				<Table.Row class="hover:bg-transparent">
					<Table.Cell class="px-0 py-px text-ink-muted">{k}</Table.Cell>
					<Table.Cell class="py-px pr-0 pl-3.5 text-right">{fixed(a)}</Table.Cell>
					<Table.Cell class="py-px pr-0 pl-3.5 text-right">{fixed(b)}</Table.Cell>
				</Table.Row>
			{/each}
		</Table.Body>
	</Table.Root>
	<Card.Description class="text-[11.5px]">
		Utilización <span class="font-mono">{pct(member.utilization)}</span> · clic para editar
	</Card.Description>
</Card.Root>
