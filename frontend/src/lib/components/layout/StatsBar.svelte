<script lang="ts">
	import StatCard from '$lib/components/ui/StatCard.svelte';
	import { fixed } from '$lib/domain/format';
	import { analysis } from '$lib/state/analysis.svelte';

	const r = $derived(analysis.result);
	const check = (key: string) => r?.checks.find((c) => c.key === key);
	const drift = $derived(check('drift'));
	const stress = $derived(check('stress'));
	const bearing = $derived(check('bearing'));
</script>

<footer class:stale={analysis.loading}>
	{#if r}
		<StatCard label="Desplazamiento techo" value={fixed(r.summary.roof_displacement_mm, 2)} unit="mm"
			detail="{r.static.lateral_label} · cortante basal {fixed(r.summary.base_shear, 0)} kN" />
		<StatCard label="Deriva máxima" value={fixed(r.summary.max_drift * 100, 3)} unit="%" status={drift?.status}
			detail={drift?.limit ? `límite ${fixed(drift.limit * 100, 2)} %` : 'sin carga lateral'} />
		<StatCard label="Utilización máxima" value={fixed(r.summary.max_utilization * 100, 0)} unit="%" status={stress?.status}
			detail="σ / 0.45 f'c · {stress?.detail}" />
		<StatCard label="Presión en el suelo" value={fixed(r.summary.max_bearing_pressure, 0)} unit="kPa" status={bearing?.status}
			detail={bearing?.limit ? `admisible ${bearing.limit} kPa · ${bearing.detail}` : 'base empotrada'} />
		<StatCard label="Periodo fundamental" value={fixed(r.summary.fundamental_period ?? NaN, 3)} unit="s"
			detail={r.time_history ? `sismo: techo máx ${fixed(r.time_history.max_roof_displacement_mm)} mm` : `peso ${fixed(r.summary.total_weight, 0)} kN`} />
	{:else}
		<StatCard label="Estado" value={analysis.loading ? 'Analizando…' : '—'} />
	{/if}
</footer>

<style>
	footer { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 1px; background: var(--line); border-top: 1px solid var(--line); transition: opacity 0.2s; }
	.stale { opacity: 0.6; }
</style>
