<script lang="ts">
	import type { SystemKey, ZoneKey } from '$lib/api/types';
	import { analysis } from '$lib/state/analysis.svelte';
	import SegmentedField from './SegmentedField.svelte';
	import SelectField from './SelectField.svelte';

	/** Zona sísmica (Tabla N° 1) y sistema estructural (Tabla N° 7) de la E.030. */
	let { zone = $bindable(), system = $bindable() }: { zone: ZoneKey; system: SystemKey } = $props();

	const zones = $derived(
		(analysis.catalog?.zones ?? []).map((z) => ({ value: String(z.zone), label: String(z.zone), Z: z.Z }))
	);
	const systems = $derived(
		(analysis.catalog?.systems ?? []).map((s) => ({ value: s.key as SystemKey, label: `${s.label} · R0 ${s.R0}` }))
	);
	const Z = $derived(zones.find((z) => z.value === String(zone))?.Z);
</script>

<SegmentedField
	label="Zona sísmica{Z ? ` · Z = ${Z}` : ''}"
	bind:value={() => String(zone), (v) => (zone = Number(v) as ZoneKey)}
	options={zones}
/>
<SelectField label="Sistema" bind:value={system} options={systems} />
