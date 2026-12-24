<script lang="ts">
	import * as Field from '$lib/components/ui/field';
	import * as Select from '$lib/components/ui/select';
	import { analysis } from '$lib/state/analysis.svelte';
	import NumberField from './NumberField.svelte';

	/**
	 * Intensidad del sismo: escala de Mercalli y PGA enlazadas. Elegir una intensidad fija la PGA
	 * típica de ese grado; escribir una PGA muestra el grado que le corresponde.
	 */
	let { pga = $bindable() }: { pga: number } = $props();

	const levels = $derived(analysis.catalog?.intensities ?? []);
	// grado de Mercalli de la PGA actual: el último cuyo valor típico no supera la PGA (con media banda de margen)
	const current = $derived.by(() => {
		let found = levels[0];
		for (let i = 0; i < levels.length; i++) {
			const mid = i > 0 ? Math.sqrt(levels[i - 1].pga * levels[i].pga) : 0;
			if (pga >= mid) found = levels[i];
		}
		return found;
	});
	const id = `mmi-${Math.random().toString(36).slice(2, 9)}`;
</script>

<Field.Field orientation="horizontal" class="gap-2.5">
	<Field.Label for={id} class="text-[13px] font-normal text-ink-2" title="Escala de Mercalli Modificada">
		Intensidad
	</Field.Label>
	<Select.Root
		type="single"
		bind:value={
			() => (current ? String(current.mmi) : ''),
			(v) => {
				const level = levels.find((l) => String(l.mmi) === v);
				if (level) pga = level.pga;
			}
		}
	>
		<Select.Trigger {id} size="sm" class="h-8 w-[9.5rem] flex-none text-[13px] shadow-none">
			<span class="truncate">{current ? `${current.roman} · ${current.label.split(':')[0]}` : ''}</span>
		</Select.Trigger>
		<Select.Content>
			{#each levels as l (l.mmi)}
				<Select.Item value={String(l.mmi)} label={l.roman} class="text-[13px]">
					<span class="w-9 font-mono">{l.roman}</span>
					<span class="flex-1">{l.label}</span>
					<span class="font-mono text-[11px] text-ink-faint">{l.pga.toFixed(2)} g</span>
				</Select.Item>
			{/each}
		</Select.Content>
	</Select.Root>
</Field.Field>
<NumberField label="PGA del suelo" unit="g" bind:value={pga} step={0.05} min={0.01} max={2} />
<Field.Description class="text-xs">
	El registro se escala para que su pico alcance esta PGA. Mercalli ↔ PGA según Wald et al. (1999): una correlación
	aproximada.
</Field.Description>
