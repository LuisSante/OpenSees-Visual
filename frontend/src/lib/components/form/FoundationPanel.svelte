<script lang="ts">
	import { analysis } from '$lib/state/analysis.svelte';
	import { building } from '$lib/state/building.svelte';
	import Panel from './Panel.svelte';
	import PairField from './PairField.svelte';
	import SoilPicker from './SoilPicker.svelte';

	const fd = building.form.foundation;
	const soils = $derived(analysis.catalog?.soils ?? []);
	const current = $derived(soils.find((s) => s.key === fd.soil)?.name.split(' (')[0] ?? '');
</script>

<Panel title="Suelo y cimientos" aside={current}>
	<SoilPicker bind:value={fd.soil} {soils} />
	<PairField label="Zapata B × L" bind:a={fd.footing_width} bind:b={fd.footing_length} step={0.25} />
	<p class="hint">B se mide en el plano del pórtico (el que se dibuja) y L en perpendicular.</p>
</Panel>

<style>
	.hint { font-size: 12px; color: var(--muted); margin: 0; }
</style>
