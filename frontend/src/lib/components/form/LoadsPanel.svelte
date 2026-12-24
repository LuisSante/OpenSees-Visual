<script lang="ts">
	import type { LateralKind } from '$lib/api/types';
	import SeismicSummary from '$lib/components/layout/SeismicSummary.svelte';
	import { analysis } from '$lib/state/analysis.svelte';
	import { building } from '$lib/state/building.svelte';
	import NumberField from './NumberField.svelte';
	import Panel from './Panel.svelte';
	import SegmentedField from './SegmentedField.svelte';
	import SeismicFields from './SeismicFields.svelte';
	import UseLoadsFields from './UseLoadsFields.svelte';

	const l = building.form.loads;
	const lateralOptions: { value: LateralKind; label: string }[] = [
		{ value: 'seismic', label: 'Sismo' },
		{ value: 'wind', label: 'Viento' },
		{ value: 'none', label: 'Ninguna' }
	];
</script>

<Panel value="loads" title="Cargas (E.020 · E.030)" aside="CM {l.dead} · CV {l.live} kPa">
	<UseLoadsFields bind:use={l.use} bind:dead={l.dead} bind:live={l.live} />
	<NumberField label="Ancho tributario" unit="m" bind:value={l.tributary_width} step={0.5} />
	<SeismicFields bind:zone={l.seismic.zone} bind:system={l.seismic.system} />
	<SegmentedField label="Carga lateral" bind:value={l.lateral} options={lateralOptions} />
	{#if l.lateral === 'wind'}
		<NumberField label="Velocidad (E.020)" unit="km/h" bind:value={l.wind.speed} step={5} min={75} />
	{/if}
	{#if l.lateral === 'seismic' && analysis.result?.seismic}
		<SeismicSummary s={analysis.result.seismic} />
	{/if}
</Panel>
