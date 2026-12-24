<script lang="ts">
	import { analysis } from '$lib/state/analysis.svelte';
	import { building } from '$lib/state/building.svelte';
	import NumberField from './NumberField.svelte';
	import Panel from './Panel.svelte';
	import SelectField from './SelectField.svelte';
	import SwitchField from './SwitchField.svelte';
	import * as Field from '$lib/components/ui/field';

	const d = building.form.dynamics;
	const records = $derived(
		(analysis.catalog?.records ?? [{ key: 'tabas_fn', name: 'Tabas 1978' }]).map((r) => ({
			value: r.key,
			label: r.name.split(' (')[0]
		}))
	);
</script>

<Panel value="dynamics" title="Dinámica y sismo" aside={d.time_history.enabled ? 'espectro E.030' : 'sin sismo'}>
	<NumberField label="Modos a mostrar" bind:value={d.modes} min={0} max={10} />
	<SwitchField label="Análisis sísmico en el tiempo" bind:checked={d.time_history.enabled} />
	{#if d.time_history.enabled}
		<SelectField label="Registro" bind:value={d.time_history.record} options={records} />
		<NumberField label="Factor sobre el espectro" unit="×" bind:value={d.time_history.scale} step={0.1} />
		<Field.Description class="text-xs">
			El registro se escala para no quedar por debajo del espectro elástico de la E.030 (R = 1) entre 0.2·T1 y 1.5·T1.
			Usa la zona, el uso y el suelo elegidos.
		</Field.Description>
		<NumberField label="Duración" unit="s" bind:value={d.time_history.duration} />
		<NumberField label="Amortiguamiento ξ" bind:value={d.time_history.damping} step={0.01} />
	{/if}
</Panel>
