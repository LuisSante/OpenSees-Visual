<script lang="ts">
	import { analysis } from '$lib/state/analysis.svelte';
	import { building } from '$lib/state/building.svelte';
	import NumberField from './NumberField.svelte';
	import Panel from './Panel.svelte';
	import SelectField from './SelectField.svelte';

	const d = building.form.dynamics;
	const records = $derived(
		(analysis.catalog?.records ?? [{ key: 'tabas_fn', name: 'Tabas 1978' }]).map((r) => ({ value: r.key, label: r.name }))
	);
</script>

<Panel title="Dinámica y sismo" open={false}>
	<NumberField label="Modos a mostrar" bind:value={d.modes} min={0} max={10} />
	<label class="check"><span>Análisis sísmico en el tiempo</span><input type="checkbox" bind:checked={d.time_history.enabled} /></label>
	{#if d.time_history.enabled}
		<SelectField label="Registro" bind:value={d.time_history.record} options={records} />
		<NumberField label="Factor de escala" bind:value={d.time_history.scale} step={0.1} />
		<NumberField label="Duración [s]" bind:value={d.time_history.duration} />
		<NumberField label="Amortiguamiento ξ" bind:value={d.time_history.damping} step={0.01} />
	{/if}
</Panel>

<style>
	.check { display: flex; justify-content: space-between; align-items: center; font-size: 13px; margin-bottom: 6px; }
</style>
