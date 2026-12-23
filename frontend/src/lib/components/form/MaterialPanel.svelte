<script lang="ts">
	import { building } from '$lib/state/building.svelte';
	import NumberField from './NumberField.svelte';
	import Panel from './Panel.svelte';
	import PairField from './PairField.svelte';
	const f = building.form;
</script>

<Panel title="Concreto y secciones">
	<NumberField label="f'c [MPa]" bind:value={f.material.fc} />
	<PairField label="Columnas b × h [m]" bind:a={f.sections.column.b} bind:b={f.sections.column.h} />
	<PairField label="Vigas b × h [m]" bind:a={f.sections.beam.b} bind:b={f.sections.beam.h} />
	<p class="hint">Haz <b>clic en una viga o columna</b> del dibujo para cambiar solo esa, su piso o todas las de su tipo.</p>
	<button type="button" onclick={() => building.clearAll()} disabled={!building.overrideCount}>
		Quitar secciones editadas ({building.overrideCount})
	</button>
</Panel>

<style>
	.hint { font-size: 11.5px; color: var(--muted); margin: 0 0 8px; }
	button { width: 100%; padding: 7px; border: 1px solid var(--line); border-radius: var(--radius); background: #fff; cursor: pointer; }
	button:disabled { opacity: 0.5; cursor: default; }
</style>
