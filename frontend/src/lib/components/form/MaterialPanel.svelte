<script lang="ts">
	import { building } from '$lib/state/building.svelte';
	import NumberField from './NumberField.svelte';
	import MousePointerClick from '@lucide/svelte/icons/mouse-pointer-click';
	import RotateCcw from '@lucide/svelte/icons/rotate-ccw';
	import { Badge } from '$lib/components/ui/badge';
	import { Button } from '$lib/components/ui/button';
	import * as Field from '$lib/components/ui/field';
	import Panel from './Panel.svelte';
	import PairField from './PairField.svelte';
	const f = building.form;
</script>

<Panel value="material" title="Concreto y secciones" aside="f'c {f.material.fc} MPa">
	<NumberField label="Resistencia f'c" unit="MPa" bind:value={f.material.fc} />
	<PairField label="Columnas b × h" bind:a={f.sections.column.b} bind:b={f.sections.column.h} />
	<PairField label="Vigas b × h" bind:a={f.sections.beam.b} bind:b={f.sections.beam.h} />
	<Field.Description class="mt-0.5 flex gap-2 text-xs leading-snug">
		<MousePointerClick class="mt-px size-3.5 flex-none text-ink-faint" aria-hidden="true" />
		<span>Clic en una viga o columna del dibujo para cambiar solo esa, su piso o todas las de su tipo.</span>
	</Field.Description>
	{#if building.overrideCount}
		<Button variant="secondary" size="sm" class="h-7 justify-start text-[12.5px]" onclick={() => building.clearAll()}>
			<Badge class="h-4 min-w-4 bg-mauve px-1 font-mono text-[10.5px] text-white">{building.overrideCount}</Badge>
			{building.overrideCount === 1 ? 'sección editada' : 'secciones editadas'}
			<span class="ml-auto flex items-center gap-1 text-ink-muted">
				<RotateCcw class="size-3.5" aria-hidden="true" />Restaurar
			</span>
		</Button>
	{/if}
</Panel>
