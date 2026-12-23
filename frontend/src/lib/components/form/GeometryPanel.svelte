<script lang="ts">
	import { building } from '$lib/state/building.svelte';
	import NumberField from './NumberField.svelte';
	import Panel from './Panel.svelte';
	const g = building.form.geometry;
</script>

<Panel value="geometry" title="Geometría" aside="{g.stories} pisos · {g.bays} vanos">
	<NumberField label="Pisos" bind:value={g.stories} min={1} max={20} />
	<NumberField label="Vanos" bind:value={g.bays} min={1} max={10} />
	<NumberField label="Luz de vano" unit="m" bind:value={g.span} step={0.5} />
	<NumberField label="Altura 1.er piso" unit="m" bind:value={g.first_story_height} step={0.1} />
	<NumberField label="Altura de pisos" unit="m" bind:value={g.story_height} step={0.1} />
</Panel>
