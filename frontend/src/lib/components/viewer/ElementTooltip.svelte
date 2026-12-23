<script lang="ts">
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

<div
	class="pointer-events-none absolute z-2 rounded-md border border-rule-strong bg-surface px-[11px] py-[9px] text-xs whitespace-nowrap shadow-lg"
	style:left="{x + 14}px"
	style:top="{y + 14}px"
>
	<span class="eyebrow">{el.kind === 'beam' ? 'Viga' : 'Columna'} {el.id}</span>
	<div class="text-[11.5px] text-ink-muted">
		piso {el.story} · <span class="font-mono">{sectionLabel(el.b, el.h)}</span> cm{el.overridden ? ' · editada' : ''}
	</div>
	<table
		class="my-1.5 border-collapse font-mono text-[11px] [&_td]:border-t [&_td]:border-rule [&_td]:py-px [&_td]:pl-3.5 [&_td]:text-right [&_td:first-child]:pl-0 [&_td:first-child]:text-left [&_td:first-child]:text-ink-muted [&_th]:pb-0.5 [&_th]:pl-3.5 [&_th]:text-right [&_th]:font-medium [&_th]:text-ink-faint"
	>
		<thead><tr><th></th><th>nudo i</th><th>nudo j</th></tr></thead>
		<tbody>
			{#each rows as [k, a, b] (k)}<tr><td>{k}</td><td>{fixed(a)}</td><td>{fixed(b)}</td></tr>{/each}
		</tbody>
	</table>
	<div class="text-[11.5px] text-ink-muted">
		Utilización <span class="font-mono">{pct(member.utilization)}</span> · clic para editar
	</div>
</div>
