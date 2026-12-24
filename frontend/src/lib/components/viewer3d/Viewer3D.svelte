<script lang="ts">
	import { Canvas } from '@threlte/core';
	import Maximize from '@lucide/svelte/icons/maximize';
	import Pause from '@lucide/svelte/icons/pause';
	import Play from '@lucide/svelte/icons/play';
	import { Badge } from '$lib/components/ui/badge';
	import { Button } from '$lib/components/ui/button';
	import * as Card from '$lib/components/ui/card';
	import { Label } from '$lib/components/ui/label';
	import { Slider } from '$lib/components/ui/slider';
	import { Spinner } from '$lib/components/ui/spinner';
	import { Switch } from '$lib/components/ui/switch';
	import * as Table from '$lib/components/ui/table';
	import { KIND_LABEL } from '$lib/domain/frame3d';
	import { fixed, sectionLabel } from '$lib/domain/format';
	import { analysis3d } from '$lib/state/analysis3d.svelte';
	import { viewer3d } from '$lib/state/viewer3d.svelte';
	import { UTILIZATION_BANDS } from '$lib/viz/style';
	import Scene from './Scene.svelte';

	let frameNonce = $state(0);
	const r = $derived(analysis3d.result);
	const mode = $derived(r?.modes.find((m) => m.number === viewer3d.mode) ?? null);
	const hovered = $derived.by(() => {
		if (!r || viewer3d.hoverId === null) return null;
		const e = r.model.elements.find((x) => x.id === viewer3d.hoverId);
		const m = r.static.members.find((x) => x.id === viewer3d.hoverId);
		return e && m ? { e, m } : null;
	});
	const DOMINANT = { x: 'traslación X', y: 'traslación Y', torsion: 'torsión' } as const;
	// flexión alrededor de los ejes locales z (con h) e y (con b), con el nombre que tiene en cada elemento
	const bending = $derived(
		hovered?.e.kind === 'column' ? ['M en plano XZ', 'M en plano YZ'] : ['M vertical', 'M horizontal']
	);
</script>

<div class="relative h-full min-h-0">
	{#if r}
		<Canvas>
			<Scene result={r} {frameNonce} />
		</Canvas>
	{:else}
		<div class="grid h-full place-items-center text-sm text-ink-muted">
			{#if analysis3d.loading}<span class="flex items-center gap-2"><Spinner /> Analizando…</span>{/if}
		</div>
	{/if}

	{#if r}
		<!-- controles de la vista -->
		<Card.Root size="sm" class="absolute top-3 left-3 w-[232px] gap-2.5 bg-card/90 px-3 py-2.5 backdrop-blur">
			<div class="flex items-center gap-2">
				<Label for="scale3d" class="text-xs font-normal text-ink-2">Escala</Label>
				<Slider id="scale3d" type="single" bind:value={viewer3d.scale} min={0} max={3} step={0.1} class="flex-1" />
				<output for="scale3d" class="w-8 text-right font-mono text-[11px] text-ink-muted">
					×{viewer3d.scale.toFixed(1)}
				</output>
			</div>
			<Label class="justify-between text-xs font-normal text-ink-2">
				Color por utilización
				<Switch
					size="sm"
					checked={viewer3d.colorBy === 'utilization'}
					onCheckedChange={(v) => (viewer3d.colorBy = v ? 'utilization' : 'kind')}
				/>
			</Label>
			<Label class="justify-between text-xs font-normal text-ink-2">
				Losas <Switch size="sm" bind:checked={viewer3d.slabs} />
			</Label>
			<Label class="justify-between text-xs font-normal text-ink-2">
				Modelo sin deformar <Switch size="sm" bind:checked={viewer3d.ghost} />
			</Label>
			<div class="flex gap-1.5">
				<Button variant="outline" size="sm" class="flex-1" onclick={() => frameNonce++}>
					<Maximize /> Encuadrar
				</Button>
				{#if viewer3d.mode !== null || viewer3d.seismic}
					<Button
						variant="outline"
						size="icon-sm"
						aria-label={viewer3d.playing ? 'Pausar' : 'Reproducir'}
						onclick={() => (viewer3d.playing = !viewer3d.playing)}
					>
						{#if viewer3d.playing}<Pause />{:else}<Play />{/if}
					</Button>
				{/if}
			</div>
		</Card.Root>

		<!-- leyenda -->
		<Card.Root size="sm" class="absolute bottom-3 left-3 gap-1.5 bg-card/90 px-3 py-2 backdrop-blur">
			{#if viewer3d.seismic && r.time_history}
				<Card.Title class="eyebrow text-[10px]">
					Sismo en {r.time_history.direction.toUpperCase()} · {r.time_history.record_name}
				</Card.Title>
				<p class="font-mono text-xs text-ink-2">
					deformada ×{fixed(viewer3d.scale, 1)} sobre la escala automática · colores: utilización estática
				</p>
			{:else if mode}
				<Card.Title class="eyebrow text-[10px]">Modo {mode.number} · {DOMINANT[mode.dominant]}</Card.Title>
				<p class="font-mono text-xs text-ink-2">
					T = {fixed(mode.period, 3)} s · masa X {fixed(mode.participation[0] * 100, 0)} % · Y {fixed(
						mode.participation[1] * 100,
						0
					)} % · giro {fixed(mode.participation[2] * 100, 0)} %
				</p>
			{:else if viewer3d.colorBy === 'utilization'}
				<Card.Title class="text-[11px] font-semibold text-ink-2">
					Utilización <span class="font-mono font-normal text-ink-muted">σ / σadm</span>
				</Card.Title>
				<ul class="flex gap-3 text-[11.5px] text-ink-2">
					{#each UTILIZATION_BANDS as b (b.label)}
						<li class="flex items-center gap-1.5">
							<i class="size-2.5 rounded-sm" style:background={b.color}></i>{b.label}
						</li>
					{/each}
				</ul>
			{:else}
				<Card.Title class="eyebrow text-[10px]">Elementos</Card.Title>
				<ul class="flex gap-3 text-[11.5px] text-ink-2">
					<li class="flex items-center gap-1.5"><i class="size-2.5 rounded-sm bg-ink-2"></i>Columnas</li>
					<li class="flex items-center gap-1.5"><i class="size-2.5 rounded-sm bg-blue"></i>Vigas X</li>
					<li class="flex items-center gap-1.5"><i class="size-2.5 rounded-sm bg-mauve"></i>Vigas Y</li>
				</ul>
			{/if}
			<p class="text-[11px] text-ink-faint">Arrastra para girar · rueda para acercar · clic derecho para mover</p>
		</Card.Root>

		<!-- ejes -->
		<div class="absolute right-3 bottom-3 font-mono text-[11px] text-ink-muted">
			<Badge variant="outline" class="bg-card/90">X → frente · Y → fondo · Z ↑</Badge>
		</div>

		{#if hovered && viewer3d.pointer}
			<Card.Root
				size="sm"
				class="pointer-events-none absolute z-10 w-[220px] gap-1.5 px-3 py-2 shadow-md"
				style="left: {viewer3d.pointer.x + 14}px; top: {viewer3d.pointer.y + 14}px"
			>
				<Card.Title class="eyebrow text-[10px]">
					{KIND_LABEL[hovered.e.kind]}
					{hovered.e.id} · piso {hovered.e.story}
				</Card.Title>
				<Card.Description class="text-xs">
					{sectionLabel(hovered.e.b, hovered.e.h)} cm · L = {fixed(hovered.e.length, 2)} m
				</Card.Description>
				<Table.Root class="font-mono text-[11.5px]">
					<Table.Body>
						<Table.Row>
							<Table.Cell class="py-0.5 font-sans">N</Table.Cell><Table.Cell class="py-0.5 text-right">
								{fixed(Math.abs(hovered.m.axial), 1)} kN {hovered.m.axial < 0 ? 'C' : 'T'}
							</Table.Cell>
						</Table.Row>
						<Table.Row>
							<Table.Cell class="py-0.5 font-sans">{bending[0]}</Table.Cell><Table.Cell class="py-0.5 text-right">
								{fixed(hovered.m.moment_strong, 1)} kN·m
							</Table.Cell>
						</Table.Row>
						<Table.Row>
							<Table.Cell class="py-0.5 font-sans">{bending[1]}</Table.Cell><Table.Cell class="py-0.5 text-right">
								{fixed(hovered.m.moment_weak, 1)} kN·m
							</Table.Cell>
						</Table.Row>
						<Table.Row>
							<Table.Cell class="py-0.5 font-sans">Torsión</Table.Cell><Table.Cell class="py-0.5 text-right">
								{fixed(hovered.m.torsion, 2)} kN·m
							</Table.Cell>
						</Table.Row>
						<Table.Row>
							<Table.Cell class="py-0.5 font-sans">Utilización</Table.Cell><Table.Cell class="py-0.5 text-right">
								{fixed(hovered.m.utilization * 100, 0)} %
							</Table.Cell>
						</Table.Row>
					</Table.Body>
				</Table.Root>
			</Card.Root>
		{/if}
	{/if}
</div>
