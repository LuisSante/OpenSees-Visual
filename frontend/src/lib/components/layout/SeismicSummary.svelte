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
		['T emp.', `${fixed(s.empirical_period, 3)} s`, `hn/CT · hn ${fixed(s.height, 1)} m`],
		['R', fixed(s.R, 2), `R0 ${s.R0} · Ia ${s.Ia} · Ip ${s.Ip}`],
		['ZUCS/R', fixed(s.coefficient, 4), `k = ${fixed(s.k, 2)}`],
		['P', `${fixed(s.weight, 0)} kN`, 'peso sísmico'],
		[
			'V',
			`${fixed(s.base_shear, 1)} kN`,
			s.static_allowed ? 'cortante basal' : 'cortante basal · estático no permitido'
		],
		['Δinel.', `× ${fixed(s.inelastic_factor, 2)}`, s.Ip * s.Ia < 1 ? '0.85·R (irregular)' : '0.75·R (regular)']
	]);
	const sp = $derived(s.spectral);
	const dynRows = $derived(
		sp
			? [
					['modos', String(sp.modes_used), `masa efectiva ${fixed(sp.mass_ratio * 100, 1)} % (≥ 90 %)`],
					[
						'V din.',
						`${fixed(sp.base_shear, 1)} kN`,
						`${fixed((sp.base_shear / s.base_shear) * 100, 0)} % del estático`
					],
					[
						'escala',
						`× ${fixed(sp.scale_factor, 2)}`,
						`mínimo ${fixed(sp.min_fraction * 100, 0)} % del V estático (art. 29.4)`
					],
					['Δ máx.', `${fixed(sp.max_drift * 100, 3)} %`, 'inelástica · CQC · límite 0.70 %']
				]
			: []
	);
</script>

<div class="rounded-md border border-rule bg-sunken/60 px-2.5 py-1.5">
	<p class="mb-1 eyebrow text-[10px] text-ink-faint">E.030 · estático equivalente (art. 28)</p>
	<Table.Root class="text-[12px]">
		<Table.Body>
			{#each rows as [sym, value, note] (sym)}
				<Table.Row class="border-0 hover:bg-transparent">
					<Table.Cell class="w-14 py-[1px] pl-0 font-mono text-ink-2">{sym}</Table.Cell>
					<Table.Cell class="py-[1px] text-right font-mono text-ink">{value}</Table.Cell>
					<Table.Cell class="truncate py-[1px] pr-0 text-[11px] text-ink-faint" title={note}>{note}</Table.Cell>
				</Table.Row>
			{/each}
		</Table.Body>
	</Table.Root>
	{#if sp}
		<p class="mt-2 mb-1 eyebrow text-[10px] text-ink-faint">E.030 · modal espectral (art. 29)</p>
		<Table.Root class="text-[12px]">
			<Table.Body>
				{#each dynRows as [sym, value, note] (sym)}
					<Table.Row class="border-0 hover:bg-transparent">
						<Table.Cell class="w-14 py-[1px] pl-0 font-mono text-ink-2">{sym}</Table.Cell>
						<Table.Cell class="py-[1px] text-right font-mono text-ink">{value}</Table.Cell>
						<Table.Cell class="truncate py-[1px] pr-0 text-[11px] text-ink-faint" title={note}>{note}</Table.Cell>
					</Table.Row>
				{/each}
			</Table.Body>
		</Table.Root>
	{/if}
	<p class="mt-1.5 text-[11px] leading-snug text-ink-muted">
		{s.irregularities.length ? s.irregularities.join(' · ') : 'Sin irregularidades de rigidez ni torsionales.'}
	</p>
</div>
