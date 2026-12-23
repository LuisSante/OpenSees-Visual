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
	<p class="mt-0.5 flex gap-2 text-xs leading-snug text-ink-muted">
		<svg class="mt-px size-3.5 flex-none fill-ink-faint" viewBox="0 0 16 16" aria-hidden="true">
			<path d="M3 2l9 6-4 1 2 4-2 1-2-4-3 3z" />
		</svg>
		Clic en una viga o columna del dibujo para cambiar solo esa, su piso o todas las de su tipo.
	</p>
	{#if building.overrideCount}
		<button
			type="button"
			class="flex h-7 items-center gap-2 rounded bg-sunken px-2 text-[12.5px] font-medium text-ink-2 hover:text-ink"
			onclick={() => building.clearAll()}
		>
			<span class="size-2 rounded-full bg-mauve"></span>
			{building.overrideCount}
			{building.overrideCount === 1 ? 'sección editada' : 'secciones editadas'} · Restaurar
		</button>
	{/if}
</Panel>
