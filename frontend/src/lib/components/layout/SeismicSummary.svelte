<script lang="ts">
	import type { SeismicOut } from '$lib/api/types';
	import * as Table from '$lib/components/ui/table';
	import { fixed } from '$lib/domain/format';

	/** Parámetros y resultado del análisis estático equivalente de la E.030, como en una memoria de cálculo. */
	let { s }: { s: SeismicOut } = $props();

	const rows = $derived([
		['Z', fixed(s.Z, 2), `zona ${s.zone}`],
		['U', fixed(s.U, 1), `categoría ${s.category}`],
		['S', fixed(s.S, 2), `${s.profile} · TP ${s.TP} s · TL ${s.TL} s`],
		['T', `${fixed(s.T, 3)} s`, `análisis modal${s.direction ? ` en ${s.direction.toUpperCase()}` : ''}`],
		['C', fixed(s.C, 2), 'factor de amplificación'],
		['R', fixed(s.R, 2), `R0 ${s.R0} · Ip ${s.Ip} · Ia 1`],
		['ZUCS/R', fixed(s.coefficient, 4), `k = ${fixed(s.k, 2)}`],
		['P', `${fixed(s.weight, 0)} kN`, 'peso sísmico'],
		['V', `${fixed(s.base_shear, 1)} kN`, 'cortante basal'],
		['Δinel.', `× ${fixed(s.inelastic_factor, 2)}`, s.Ip < 1 ? '0.85·R (irregular)' : '0.75·R (regular)']
	]);
</script>

<div class="rounded-md border border-rule bg-sunken/60 px-2.5 py-1.5">
	<p class="mb-1 eyebrow text-[10px] text-ink-faint">E.030 · análisis estático</p>
	<Table.Root class="text-[12px]">
		<Table.Body>
			{#each rows as [sym, value, note] (sym)}
				<Table.Row class="border-0 hover:bg-transparent">
					<Table.Cell class="w-14 py-[1px] pl-0 font-mono text-ink-2">{sym}</Table.Cell>
					<Table.Cell class="py-[1px] text-right font-mono text-ink">{value}</Table.Cell>
					<Table.Cell class="truncate py-[1px] pr-0 text-[11px] text-ink-faint">{note}</Table.Cell>
				</Table.Row>
			{/each}
		</Table.Body>
	</Table.Root>
</div>
