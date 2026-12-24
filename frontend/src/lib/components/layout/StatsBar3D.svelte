<script lang="ts">
	import * as Card from '$lib/components/ui/card';
	import { Skeleton } from '$lib/components/ui/skeleton';
	import StatCard from './StatCard.svelte';
	import { fixed } from '$lib/domain/format';
	import { analysis3d } from '$lib/state/analysis3d.svelte';

	const r = $derived(analysis3d.result);
	const check = (key: string) => r?.checks.find((c) => c.key === key);
	const drift = $derived(check('drift'));
	const torsion = $derived(check('torsion'));
	const stress = $derived(check('stress'));
	const bearing = $derived(check('bearing'));
	const DOMINANT = { x: 'traslación X', y: 'traslación Y', torsion: 'torsión' } as const;
</script>

<footer class={['grid grid-cols-6 gap-2 transition-opacity', analysis3d.loading && 'opacity-60']}>
	{#if r}
		<StatCard
			label="Desplazamiento techo"
			value={fixed(Math.abs(r.summary.roof_displacement_mm), 2)}
			unit="mm"
			detail="{r.static.lateral_label} en {r.static.direction.toUpperCase()} · V = {fixed(r.summary.base_shear, 0)} kN"
		/>
		<StatCard
			label="Deriva máxima"
			value={fixed(r.summary.max_drift * 100, 3)}
			unit="%"
			status={drift?.status}
			detail={drift?.limit
				? `límite ${fixed(drift.limit * 100, 2)} %${r.summary.drift_factor > 1 ? ` · inelástica ×${fixed(r.summary.drift_factor, 2)}` : ''} · esquinas`
				: 'sin carga lateral'}
		/>
		<StatCard
			label="Torsión"
			value={fixed(r.summary.torsion_ratio, 2)}
			status={torsion?.status}
			detail="Δmáx / Δprom · {torsion?.detail || 'irregular si > 1.3'}"
		/>
		<StatCard
			label="Utilización máxima"
			value={fixed(r.summary.max_utilization * 100, 0)}
			unit="%"
			status={stress?.status}
			detail="σ / 0.45 f'c · {stress?.detail}"
		/>
		<StatCard
			label="Presión en el suelo"
			value={fixed(r.summary.max_bearing_pressure, 0)}
			unit="kPa"
			status={bearing?.status}
			detail={bearing?.limit ? `admisible ${bearing.limit} kPa` : 'base empotrada'}
		/>
		<StatCard
			label="Periodo fundamental"
			value={fixed(r.summary.fundamental_period, 3)}
			unit="s"
			detail="modo 1: {DOMINANT[r.modes[0].dominant]} · peso {fixed(r.summary.total_weight, 0)} kN"
		/>
	{:else}
		{#each { length: 6 }, i (i)}
			<Card.Root size="sm" class="gap-2 px-3 py-2.5">
				<Skeleton class="h-3 w-24" />
				<Skeleton class="h-6 w-16" />
				<Skeleton class="h-3 w-32" />
			</Card.Root>
		{/each}
	{/if}
</footer>
