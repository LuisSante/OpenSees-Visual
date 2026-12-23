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

<div class="tip" style:left="{x + 14}px" style:top="{y + 14}px">
	<strong>{el.kind === 'beam' ? 'Viga' : 'Columna'} {el.id}</strong> · piso {el.story} · {sectionLabel(el.b, el.h)} cm{el.overridden ? ' (editada)' : ''}
	<table>
		<thead><tr><th></th><th>nudo i</th><th>nudo j</th></tr></thead>
		<tbody>
			{#each rows as [k, a, b] (k)}<tr><td>{k}</td><td>{fixed(a)}</td><td>{fixed(b)}</td></tr>{/each}
		</tbody>
	</table>
	Utilización {pct(member.utilization)} · clic para editar
</div>

<style>
	.tip { position: absolute; pointer-events: none; background: rgba(16, 24, 40, 0.94); color: #fff; padding: 10px 12px; border-radius: var(--radius); font-size: 12px; z-index: 2; white-space: nowrap; box-shadow: var(--shadow-lg); }
	strong { font-weight: 600; }
	table { border-collapse: collapse; margin: 4px 0; font-variant-numeric: tabular-nums; }
	th { font-weight: 500; color: #cbd5e1; text-align: right; padding: 0 0 0 14px; }
	td { text-align: right; padding: 0 0 0 14px; }
	td:first-child { text-align: left; padding: 0; }
</style>
