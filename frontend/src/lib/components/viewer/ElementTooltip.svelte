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
	<span class="eyebrow">{el.kind === 'beam' ? 'Viga' : 'Columna'} {el.id}</span>
	<div class="sub">piso {el.story} · <span class="mono">{sectionLabel(el.b, el.h)}</span> cm{el.overridden ? ' · editada' : ''}</div>
	<table>
		<thead><tr><th></th><th>nudo i</th><th>nudo j</th></tr></thead>
		<tbody>
			{#each rows as [k, a, b] (k)}<tr><td>{k}</td><td>{fixed(a)}</td><td>{fixed(b)}</td></tr>{/each}
		</tbody>
	</table>
	<div class="sub">Utilización <span class="mono">{pct(member.utilization)}</span> · clic para editar</div>
</div>

<style>
	.tip {
		position: absolute; pointer-events: none; z-index: 2; white-space: nowrap; padding: 9px 11px;
		background: var(--panel); border: 1px solid var(--line-strong); border-radius: var(--radius); box-shadow: var(--shadow-lg);
		font-size: 12px; color: var(--ink);
	}
	.sub { color: var(--muted); font-size: 11.5px; }
	table { border-collapse: collapse; margin: 6px 0; font-family: var(--font-mono); font-size: 11px; }
	th { font-weight: 500; color: var(--subtle); text-align: right; padding: 0 0 2px 14px; }
	td { text-align: right; padding: 1px 0 1px 14px; border-top: 1px solid var(--line); }
	td:first-child { text-align: left; padding-left: 0; color: var(--muted); }
</style>
