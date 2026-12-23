<script lang="ts">
	import { analysis } from '$lib/state/analysis.svelte';
	import { building } from '$lib/state/building.svelte';
	import NumberField from './NumberField.svelte';
	import Panel from './Panel.svelte';
	import SelectField from './SelectField.svelte';

	const d = building.form.dynamics;
	const records = $derived(
		(analysis.catalog?.records ?? [{ key: 'tabas_fn', name: 'Tabas 1978' }]).map((r) => ({ value: r.key, label: r.name.split(' (')[0] }))
	);
</script>

<Panel title="Dinámica y sismo" open={false} aside={d.time_history.enabled ? `${d.time_history.scale}× registro` : 'sin sismo'}>
	<NumberField label="Modos a mostrar" bind:value={d.modes} min={0} max={10} />
	<label class="switch">
		<span>Análisis sísmico en el tiempo</span>
		<input type="checkbox" bind:checked={d.time_history.enabled} />
		<i aria-hidden="true"></i>
	</label>
	{#if d.time_history.enabled}
		<SelectField label="Registro" bind:value={d.time_history.record} options={records} />
		<NumberField label="Factor de escala" unit="×" bind:value={d.time_history.scale} step={0.1} />
		<NumberField label="Duración" unit="s" bind:value={d.time_history.duration} />
		<NumberField label="Amortiguamiento ξ" bind:value={d.time_history.damping} step={0.01} />
	{/if}
</Panel>

<style>
	.switch { display: flex; align-items: center; justify-content: space-between; font-size: 13px; color: var(--ink-2); cursor: pointer; }
	.switch input { position: absolute; opacity: 0; pointer-events: none; }
	.switch i { position: relative; width: 34px; height: 20px; border-radius: 999px; background: var(--line-strong); transition: background 0.15s; }
	.switch i::after { content: ''; position: absolute; top: 2px; left: 2px; width: 16px; height: 16px; border-radius: 50%; background: #fff; box-shadow: var(--shadow-sm); transition: transform 0.15s; }
	.switch input:checked + i { background: var(--accent); }
	.switch input:checked + i::after { transform: translateX(14px); }
	.switch input:focus-visible + i { outline: 2px solid var(--accent); outline-offset: 2px; }
</style>
