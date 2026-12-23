<script lang="ts">
	import { building } from '$lib/state/building.svelte';
	import NumberField from './NumberField.svelte';
	import Panel from './Panel.svelte';
	import PairField from './PairField.svelte';
	const f = building.form;
</script>

<Panel title="Concreto y secciones" aside="f'c {f.material.fc} MPa">
	<NumberField label="Resistencia f'c" unit="MPa" bind:value={f.material.fc} />
	<PairField label="Columnas b × h" bind:a={f.sections.column.b} bind:b={f.sections.column.h} />
	<PairField label="Vigas b × h" bind:a={f.sections.beam.b} bind:b={f.sections.beam.h} />
	<p class="hint">
		<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 2l9 6-4 1 2 4-2 1-2-4-3 3z" /></svg>
		Clic en una viga o columna del dibujo para cambiar solo esa, su piso o todas las de su tipo.
	</p>
	{#if building.overrideCount}
		<button type="button" class="clear" onclick={() => building.clearAll()}>
			<span class="dot"></span> {building.overrideCount} {building.overrideCount === 1 ? 'sección editada' : 'secciones editadas'} · Restaurar
		</button>
	{/if}
</Panel>

<style>
	.hint { display: flex; gap: 8px; font-size: 12px; color: var(--muted); margin: 2px 0 0; line-height: 1.4; }
	.hint svg { flex: none; width: 14px; height: 14px; fill: var(--subtle); margin-top: 1px; }
	.clear {
		display: flex; align-items: center; gap: 8px; height: 30px; padding: 0 10px; border: 1px solid #ddd6fe;
		border-radius: var(--radius-sm); background: #f5f3ff; color: var(--edited); font-size: 12.5px; font-weight: 500;
	}
	.clear:hover { background: #ede9fe; }
	.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--edited); }
</style>
