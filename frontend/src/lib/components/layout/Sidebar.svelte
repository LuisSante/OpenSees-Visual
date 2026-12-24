<script lang="ts">
	import CircleAlert from '@lucide/svelte/icons/circle-alert';
	import DynamicsPanel from '$lib/components/form/DynamicsPanel.svelte';
	import FoundationPanel from '$lib/components/form/FoundationPanel.svelte';
	import GeometryPanel from '$lib/components/form/GeometryPanel.svelte';
	import LoadsPanel from '$lib/components/form/LoadsPanel.svelte';
	import MaterialPanel from '$lib/components/form/MaterialPanel.svelte';
	import * as Accordion from '$lib/components/ui/accordion';
	import * as Alert from '$lib/components/ui/alert';
	import { Button } from '$lib/components/ui/button';
	import * as Card from '$lib/components/ui/card';
	import { Checkbox } from '$lib/components/ui/checkbox';
	import { Label } from '$lib/components/ui/label';
	import { Spinner } from '$lib/components/ui/spinner';
	import DimensionSwitch from './DimensionSwitch.svelte';
	import { analysis } from '$lib/state/analysis.svelte';

	let { onanalyze }: { onanalyze: () => void } = $props();

	let openPanels = $state(['geometry', 'material', 'loads', 'foundation']);
	const status = $derived(
		analysis.loading
			? 'Analizando…'
			: analysis.error
				? 'Revisa los datos'
				: analysis.elapsed !== null
					? `Analizado en ${(analysis.elapsed / 1000).toFixed(1)} s`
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
		<Card.Description class="eyebrow text-[10px] text-ink-faint">Pórtico 2D · concreto · suelo</Card.Description>
	</Card.Header>

	<form
		id="building"
		class="min-h-0 overflow-y-auto"
		novalidate
		onsubmit={(e) => {
			e.preventDefault();
			onanalyze();
		}}
	>
		<Accordion.Root type="multiple" bind:value={openPanels}>
			<GeometryPanel />
			<MaterialPanel />
			<LoadsPanel />
			<FoundationPanel />
			<DynamicsPanel />
		</Accordion.Root>
	</form>

	<Card.Footer class="grid gap-2 border-t px-4 pt-2.5 pb-3 [.border-t]:pt-2.5">
		{#if analysis.error}
			<Alert.Root variant="destructive" class="px-3 py-2">
				<CircleAlert />
				<Alert.Title class="text-xs">No se pudo analizar</Alert.Title>
				<Alert.Description class="text-xs whitespace-pre-line">{analysis.error}</Alert.Description>
			</Alert.Root>
		{/if}
		<div class="flex items-center justify-between gap-2">
			<Label
				class="cursor-pointer gap-1.5 text-[12.5px] font-normal text-ink-2"
				title="Recalcular al cambiar cualquier dato"
			>
				<Checkbox bind:checked={analysis.auto} />
				Automático
			</Label>
			<span class={['font-mono text-[11px]', analysis.loading ? 'text-blue' : 'text-ink-faint']}>{status}</span>
		</div>
		<Button
			type="submit"
			form="building"
			disabled={analysis.loading}
			class="h-[34px] w-full font-semibold tracking-[0.02em]"
		>
			{#if analysis.loading}<Spinner />{/if}
			{analysis.loading ? 'Analizando' : 'Analizar'}
		</Button>
	</Card.Footer>
</Card.Root>
