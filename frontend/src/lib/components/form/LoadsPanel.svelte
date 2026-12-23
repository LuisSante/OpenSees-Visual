<script lang="ts">
	import type { ExposureKey, LateralKind } from '$lib/api/types';
	import { analysis } from '$lib/state/analysis.svelte';
	import { building } from '$lib/state/building.svelte';
	import NumberField from './NumberField.svelte';
	import Panel from './Panel.svelte';
	import SegmentedField from './SegmentedField.svelte';
	import SelectField from './SelectField.svelte';

	const l = building.form.loads;
	const lateralOptions: { value: LateralKind; label: string }[] = [
		{ value: 'wind', label: 'Viento' },
		{ value: 'seismic', label: 'Sismo' },
		{ value: 'none', label: 'Ninguna' }
	];
	const exposures = $derived(
		(analysis.catalog?.exposures ?? [{ key: 'suburban', label: 'Suburbano' }]).map((e) => ({
			value: e.key as ExposureKey,
			label: e.label
		}))
	);
</script>

<Panel value="loads" title="Cargas" aside="{l.gravity} kN/m">
	<NumberField label="Gravitatoria en vigas" unit="kN/m" bind:value={l.gravity} step={5} />
	<SegmentedField label="Carga lateral" bind:value={l.lateral} options={lateralOptions} />
	{#if l.lateral === 'wind'}
		<NumberField label="Velocidad del viento" unit="m/s" bind:value={l.wind.speed} step={5} />
		<SelectField label="Terreno" bind:value={l.wind.exposure} options={exposures} />
		<NumberField label="Ancho de fachada" unit="m" bind:value={l.wind.facade_width} />
	{:else if l.lateral === 'seismic'}
		<NumberField label="Coeficiente sísmico Cs" bind:value={l.seismic.cs} step={0.05} />
	{/if}
</Panel>
