<script lang="ts">
	import type { UseKey } from '$lib/api/types';
	import * as Field from '$lib/components/ui/field';
	import { analysis } from '$lib/state/analysis.svelte';
	import NumberField from './NumberField.svelte';
	import SelectField from './SelectField.svelte';

	/** Uso del edificio (fija U de la E.030) y cargas de losa; al cambiar el uso, la CV toma la de la E.020. */
	let {
		use = $bindable(),
		dead = $bindable(),
		live = $bindable()
	}: { use: UseKey; dead: number; live: number } = $props();

	const uses = $derived(analysis.catalog?.uses ?? []);
	const options = $derived(uses.map((u) => ({ value: u.key as UseKey, label: u.label })));
	const current = $derived(uses.find((u) => u.key === use));
</script>

<SelectField
	label="Uso"
	bind:value={
		() => use,
		(v) => {
			use = v;
			const u = uses.find((x) => x.key === v);
			if (u) live = u.live;
		}
	}
	{options}
/>
<NumberField label="Carga muerta CM" unit="kPa" bind:value={dead} step={0.5} />
<NumberField label="Carga viva CV" unit="kPa" bind:value={live} step={0.5} />
{#if current}
	<Field.Description class="text-xs">
		Categoría {current.category} · U = {current.U} (E.030) · CV de la E.020: {current.live} kPa · peso sísmico CM +
		{current.live_fraction * 100} % CV.
	</Field.Description>
{/if}
