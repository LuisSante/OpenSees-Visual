<script lang="ts">
	import { analysis } from '$lib/state/analysis.svelte';
	import { building } from '$lib/state/building.svelte';
	import NumberField from './NumberField.svelte';
	import Panel from './Panel.svelte';
	import SelectField from './SelectField.svelte';
	import SwitchField from './SwitchField.svelte';
	import IntensityField from './IntensityField.svelte';

	const d = building.form.dynamics;
	const records = $derived(
		(analysis.catalog?.records ?? [{ key: 'tabas_fn', name: 'Tabas 1978' }]).map((r) => ({
			value: r.key,
			label: r.name.split(' (')[0]
		}))
	);
</script>

<Panel
	value="dynamics"
	title="Dinámica y sismo"
	aside={d.time_history.enabled ? `PGA ${d.time_history.pga} g` : 'sin sismo'}
>
	<NumberField label="Modos a mostrar" bind:value={d.modes} min={0} max={10} />
	<SwitchField label="Análisis sísmico en el tiempo" bind:checked={d.time_history.enabled} />
	{#if d.time_history.enabled}
		<SelectField label="Registro" bind:value={d.time_history.record} options={records} />
		<IntensityField bind:pga={d.time_history.pga} />
		<NumberField label="Duración" unit="s" bind:value={d.time_history.duration} />
		<NumberField label="Amortiguamiento ξ" bind:value={d.time_history.damping} step={0.01} />
	{/if}
</Panel>
