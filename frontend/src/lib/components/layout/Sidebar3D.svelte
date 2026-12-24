<script lang="ts">
	import CircleAlert from '@lucide/svelte/icons/circle-alert';
	import type { Direction, ExposureKey, LateralKind } from '$lib/api/types';
	import NumberField from '$lib/components/form/NumberField.svelte';
	import PairField from '$lib/components/form/PairField.svelte';
	import Panel from '$lib/components/form/Panel.svelte';
	import SegmentedField from '$lib/components/form/SegmentedField.svelte';
	import SelectField from '$lib/components/form/SelectField.svelte';
	import SoilPicker from '$lib/components/form/SoilPicker.svelte';
	import SwitchField from '$lib/components/form/SwitchField.svelte';
	import * as Accordion from '$lib/components/ui/accordion';
	import * as Alert from '$lib/components/ui/alert';
	import { Button } from '$lib/components/ui/button';
	import * as Card from '$lib/components/ui/card';
	import { Checkbox } from '$lib/components/ui/checkbox';
	import * as Field from '$lib/components/ui/field';
	import { Label } from '$lib/components/ui/label';
	import { Slider } from '$lib/components/ui/slider';
	import { Spinner } from '$lib/components/ui/spinner';
	import { analysis } from '$lib/state/analysis.svelte';
	import { analysis3d } from '$lib/state/analysis3d.svelte';
	import { building3d } from '$lib/state/building3d.svelte';
	import DimensionSwitch from './DimensionSwitch.svelte';

	let { onanalyze }: { onanalyze: () => void } = $props();

	const f = building3d.form;
	const g = f.geometry;
	const l = f.loads;
	let openPanels = $state(['geometry', 'loads', 'dynamics']);

	const lateralOptions: { value: LateralKind; label: string }[] = [
		{ value: 'seismic', label: 'Sismo' },
		{ value: 'wind', label: 'Viento' },
		{ value: 'none', label: 'Ninguna' }
	];
	const directionOptions: { value: Direction; label: string }[] = [
		{ value: 'x', label: 'X' },
		{ value: 'y', label: 'Y' }
	];
	const exposures = $derived(
		(analysis.catalog?.exposures ?? [{ key: 'suburban', label: 'Suburbano' }]).map((e) => ({
			value: e.key as ExposureKey,
			label: e.label
		}))
	);
	const soils = $derived(analysis.catalog?.soils ?? []);
	const soilName = $derived(soils.find((s) => s.key === f.foundation.soil)?.name.split(' (')[0] ?? '');
	const status = $derived(
		analysis3d.loading
			? 'Analizando…'
			: analysis3d.error
				? 'Revisa los datos'
				: analysis3d.elapsed !== null
					? `Analizado en ${(analysis3d.elapsed / 1000).toFixed(2)} s`
					: ''
	);
</script>

<Card.Root class="grid min-h-0 grid-rows-[auto_1fr_auto] gap-0 py-0">
	<Card.Header class="gap-0.5 border-b px-4 pt-3 pb-[11px] [.border-b]:pb-[11px]">
		<div class="flex items-center justify-between gap-2">
			<Card.Title class="text-base font-bold tracking-[-0.02em]">
				<h1>OpenSees Visual</h1>
			</Card.Title>
			<DimensionSwitch />
		</div>
		<Card.Description class="eyebrow text-[10px] text-ink-faint">
			Pórtico 3D · diafragma rígido · prototipo
		</Card.Description>
	</Card.Header>

	<form
		id="building3d"
		class="min-h-0 overflow-y-auto"
		novalidate
		onsubmit={(e) => {
			e.preventDefault();
			onanalyze();
		}}
	>
		<Accordion.Root type="multiple" bind:value={openPanels}>
			<Panel value="geometry" title="Geometría" aside="{g.stories} pisos · {g.bays_x}×{g.bays_y} vanos">
				<NumberField label="Pisos" bind:value={g.stories} min={1} max={20} />
				<NumberField label="Vanos en X" bind:value={g.bays_x} min={1} max={8} />
				<NumberField label="Vanos en Y" bind:value={g.bays_y} min={1} max={8} />
				<NumberField label="Luz en X" unit="m" bind:value={g.span_x} step={0.5} />
				<NumberField label="Luz en Y" unit="m" bind:value={g.span_y} step={0.5} />
				<NumberField label="Altura 1.er piso" unit="m" bind:value={g.first_story_height} step={0.1} />
				<NumberField label="Altura de pisos" unit="m" bind:value={g.story_height} step={0.1} />
			</Panel>

			<Panel value="material" title="Material y secciones" aside="f'c {f.material.fc} MPa">
				<NumberField label="f'c del concreto" unit="MPa" bind:value={f.material.fc} step={1} />
				<PairField label="Columnas b × h" bind:a={f.sections.column.b} bind:b={f.sections.column.h} />
				<PairField label="Vigas b × h" bind:a={f.sections.beam.b} bind:b={f.sections.beam.h} />
				<Field.Description class="text-xs">En columnas, h va en X; en vigas, h es el peralte.</Field.Description>
			</Panel>

			<Panel
				value="loads"
				title="Cargas"
				aside="{l.floor} kPa · {l.lateral === 'none' ? 'sin lateral' : `en ${l.direction.toUpperCase()}`}"
			>
				<NumberField label="Carga de losa" unit="kPa" bind:value={l.floor} step={0.5} />
				<SegmentedField label="Carga lateral" bind:value={l.lateral} options={lateralOptions} />
				{#if l.lateral !== 'none'}
					<SegmentedField label="Dirección" bind:value={l.direction} options={directionOptions} />
				{/if}
				{#if l.lateral === 'wind'}
					<NumberField label="Velocidad del viento" unit="m/s" bind:value={l.wind_speed} step={5} />
					<SelectField label="Terreno" bind:value={l.exposure} options={exposures} />
				{:else if l.lateral === 'seismic'}
					<NumberField label="Coeficiente sísmico Cs" bind:value={l.cs} step={0.02} />
				{/if}
				<Field.Field class="gap-1.5">
					<div class="flex items-center justify-between">
						<Field.Label for="ecc" class="text-[13px] font-normal text-ink-2">Excentricidad de masa</Field.Label>
						<output for="ecc" class="font-mono text-xs text-ink-muted">
							{(l.mass_eccentricity * 100).toFixed(0)} %
						</output>
					</div>
					<Slider id="ecc" type="single" bind:value={l.mass_eccentricity} min={-0.3} max={0.3} step={0.05} />
					<Field.Description class="text-xs">
						Desplaza el centro de masa en X: con la carga en Y aparece torsión.
					</Field.Description>
				</Field.Field>
			</Panel>

			<Panel value="foundation" title="Suelo y cimientos" aside={soilName}>
				<SoilPicker bind:value={f.foundation.soil} {soils} />
				<PairField
					label="Zapata B × L"
					bind:a={f.foundation.footing_width}
					bind:b={f.foundation.footing_length}
					step={0.25}
				/>
				<Field.Description class="text-xs">B en X y L en Y. Seis resortes por zapata.</Field.Description>
			</Panel>

			<Panel
				value="dynamics"
				title="Dinámica"
				aside="{f.modes} modos{f.time_history.enabled ? ` · sismo en ${f.time_history.direction.toUpperCase()}` : ''}"
			>
				<NumberField label="Modos" bind:value={f.modes} min={2} max={12} />
				<SwitchField label="Sismo en el tiempo" bind:checked={f.time_history.enabled} />
				{#if f.time_history.enabled}
					<SegmentedField
						label="Dirección del sismo"
						bind:value={f.time_history.direction}
						options={directionOptions}
					/>
					<NumberField label="Escala del registro" bind:value={f.time_history.scale} step={0.1} />
					<NumberField label="Duración" unit="s" bind:value={f.time_history.duration} step={5} />
					<NumberField label="Amortiguamiento ξ" bind:value={f.time_history.damping} step={0.01} />
					<Field.Description class="text-xs">
						Registro de Tabas en la base. Con excentricidad de masa, el edificio también gira.
					</Field.Description>
				{/if}
			</Panel>
		</Accordion.Root>
	</form>

	<Card.Footer class="grid gap-2 border-t px-4 pt-2.5 pb-3 [.border-t]:pt-2.5">
		{#if analysis3d.error}
			<Alert.Root variant="destructive" class="px-3 py-2">
				<CircleAlert />
				<Alert.Title class="text-xs">No se pudo analizar</Alert.Title>
				<Alert.Description class="text-xs whitespace-pre-line">{analysis3d.error}</Alert.Description>
			</Alert.Root>
		{/if}
		<div class="flex items-center justify-between gap-2">
			<Label
				class="cursor-pointer gap-1.5 text-[12.5px] font-normal text-ink-2"
				title="Recalcular al cambiar cualquier dato"
			>
				<Checkbox bind:checked={analysis3d.auto} />
				Automático
			</Label>
			<span class={['font-mono text-[11px]', analysis3d.loading ? 'text-blue' : 'text-ink-faint']}>{status}</span>
		</div>
		<Button
			type="submit"
			form="building3d"
			disabled={analysis3d.loading}
			class="h-[34px] w-full font-semibold tracking-[0.02em]"
		>
			{#if analysis3d.loading}<Spinner />{/if}
			{analysis3d.loading ? 'Analizando' : 'Analizar'}
		</Button>
	</Card.Footer>
</Card.Root>
