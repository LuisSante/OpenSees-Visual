<script lang="ts">
	import type { SoilKey } from '$lib/api/types';
	import { analysis } from '$lib/state/analysis.svelte';
	import { building } from '$lib/state/building.svelte';
	import Panel from './Panel.svelte';
	import PairField from './PairField.svelte';
	import SelectField from './SelectField.svelte';

	const fd = building.form.foundation;
	const soils = $derived(
		(analysis.catalog?.soils ?? [{ key: 'medium', name: 'Medio' }]).map((s) => ({ value: s.key as SoilKey, label: s.name.split(' (')[0] }))
	);
</script>

<Panel title="Suelo y cimientos">
	<SelectField label="Tipo de suelo" bind:value={fd.soil} options={soils} />
	<PairField label="Zapata B × L [m]" bind:a={fd.footing_width} bind:b={fd.footing_length} step={0.25} />
	<p class="hint">B es el ancho en el plano del pórtico (el que se dibuja); L es perpendicular.</p>
</Panel>

<style>
	.hint { font-size: 11.5px; color: var(--muted); margin: 0 0 4px; }
</style>
