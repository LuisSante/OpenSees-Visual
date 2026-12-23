<script lang="ts">
	import Maximize from '@lucide/svelte/icons/maximize';
	import Minus from '@lucide/svelte/icons/minus';
	import Plus from '@lucide/svelte/icons/plus';
	import { Button } from '$lib/components/ui/button';
	import { ButtonGroup } from '$lib/components/ui/button-group';
	import { Kbd } from '$lib/components/ui/kbd';
	import { Label } from '$lib/components/ui/label';
	import { Slider } from '$lib/components/ui/slider';
	import { Spinner } from '$lib/components/ui/spinner';
	import * as Tooltip from '$lib/components/ui/tooltip';
	/**
	 * Lienzo SVG del edificio. Cada capa es un <g> que dibuja una función pura de $lib/viz;
	 * cada $effect re-dibuja solo la capa cuyos datos cambiaron.
	 */
	import { select } from 'd3-selection';
	import { zoom as d3zoom, zoomIdentity, type ZoomBehavior } from 'd3-zoom';
	import { onMount } from 'svelte';
	import { fieldForView, frameIndex } from '$lib/domain/displacements';
	import { elementsInScope, type ElementGeom } from '$lib/domain/geometry';
	import type { ForceKind } from '$lib/domain/mechanics';
	import { analysis } from '$lib/state/analysis.svelte';
	import { building } from '$lib/state/building.svelte';
	import { viewer } from '$lib/state/viewer.svelte';
	import { diagramMax, renderDiagram } from '$lib/viz/layers/diagrams';
	import { renderDeformed } from '$lib/viz/layers/deformed';
	import { renderFootings } from '$lib/viz/layers/footings';
	import { renderFrame } from '$lib/viz/layers/frame';
	import { renderGround } from '$lib/viz/layers/ground';
	import { renderGroundMotion } from '$lib/viz/layers/ground-motion';
	import { renderHitTargets } from '$lib/viz/layers/hit-targets';
	import { renderLabels } from '$lib/viz/layers/labels';
	import { renderLoads } from '$lib/viz/layers/loads';
	import { makeProjection } from '$lib/viz/projection';
	import { color, memberWidth, utilizationColor } from '$lib/viz/style';
	import ElementTooltip from './ElementTooltip.svelte';
	import Legend from './Legend.svelte';
	import SectionEditor, { type Scope } from './SectionEditor.svelte';

	let { onedit }: { onedit: () => void } = $props();

	const PADDING = { top: 104, right: 110, bottom: 30, left: 130 };
	const FORCE_VIEWS: Record<string, ForceKind> = { moment: 'moment', shear: 'shear', axial: 'axial' };
	const FORCE_TITLES: Record<ForceKind, string> = {
		moment: 'Momento flector [kN·m]',
		shear: 'Fuerza cortante [kN]',
		axial: 'Fuerza axial [kN] (+ tracción)'
	};

	let svg: SVGSVGElement;
	const g: Record<string, SVGGElement> = {};
	let width = $state(0);
	let height = $state(0);
	let pointer = $state({ x: 0, y: 0 });
	let zoomBehavior: ZoomBehavior<SVGSVGElement, unknown>;

	const r = $derived(analysis.result);
	const idx = $derived(analysis.index);
	const proj = $derived(
		idx && width && height ? makeProjection(idx.bounds, { width, height, padding: PADDING }, viewer.zoom) : null
	);
	const field = $derived(r && idx ? fieldForView(viewer.view, r, idx, viewer.time, viewer.scale) : null);
	const forceKind = $derived(FORCE_VIEWS[viewer.view] ?? null);
	const width_ = (e: ElementGeom) => (proj ? memberWidth(e, proj) : 2);

	const title = $derived.by(() => {
		if (field) return field.title;
		if (forceKind && idx)
			return `${FORCE_TITLES[forceKind]}  ·  máx |${diagramMax(idx.elements, idx.members, forceKind).toFixed(1)}|`;
		if (viewer.view === 'utilization')
			return "Utilización = σ máx / (0.45 f'c),  σ = N/A + M/S  (verificación simplificada)";
		return '';
	});

	// ---------------- capas ----------------
	$effect(() => {
		if (proj && r) renderGround(select(g.ground), proj, r.model.soil, height);
	});

	$effect(() => {
		if (!proj || !r || !idx) return;
		const labels = viewer.view === 'model' ? 'pressure' : viewer.view === 'deformed' ? 'full' : 'none';
		renderFootings(select(g.footings), idx, proj, {
			rigid: r.model.soil.key === 'rigid',
			width: r.model.footing.width,
			field,
			labels
		});
	});

	$effect(() => {
		if (!proj || !idx) return;
		const v = viewer.view;
		const hover = viewer.hoverId;
		const muted = !!field || !!forceKind;
		renderFrame(select(g.frame), idx.elements, proj, {
			stroke: (e) =>
				e.id === hover
					? color.accent
					: v === 'utilization'
						? utilizationColor(idx.members.get(e.id)!.utilization)
						: muted
							? color.faint
							: e.overridden
								? color.edited
								: color.struct,
			width: (e) => (muted ? 1.5 : width_(e) + (e.id === hover ? 2 : 0))
		});
	});

	$effect(() => {
		if (proj && idx) renderDeformed(select(g.deformed), idx.elements, field, proj, width_);
	});

	$effect(() => {
		if (proj && idx)
			renderDiagram(
				select(g.diagram),
				idx.elements,
				idx.members,
				forceKind,
				proj,
				idx.extent,
				viewer.scale,
				viewer.hoverId
			);
	});

	$effect(() => {
		if (!proj || !r || !idx) return;
		const v = viewer.view;
		const mode = v === 'model' ? 'section' : v === 'utilization' ? 'utilization' : 'none';
		renderLabels(select(g.labels), idx.elements, idx.members, mode, proj, width_);
		renderLoads(
			select(g.loads),
			r.static.story_forces,
			r.static.lateral_kind,
			idx.bounds.xmin,
			proj,
			v === 'model' || v === 'deformed'
		);
	});

	$effect(() => {
		if (!proj || !r || !idx) return;
		const th = r.time_history;
		const show = viewer.view === 'seismic' && th;
		const accel = show ? th.ground_acceleration[frameIndex(th, viewer.time)] : null;
		renderGroundMotion(select(g.motion), proj, (idx.bounds.xmin + idx.bounds.xmax) / 2, accel, th?.pga ?? 1);
	});

	$effect(() => {
		if (!proj || !idx) return;
		renderHitTargets(select(g.hit), idx.elements, proj, width_, {
			enter: (id, ev) => {
				viewer.hoverId = id;
				setPointer(ev);
			},
			move: setPointer,
			leave: () => (viewer.hoverId = null),
			click: (id, ev) => {
				setPointer(ev);
				viewer.editing = { id, x: pointer.x, y: pointer.y };
			}
		});
	});

	function setPointer(ev: MouseEvent) {
		const rect = svg.getBoundingClientRect();
		pointer = { x: ev.clientX - rect.left, y: ev.clientY - rect.top };
	}

	// ---------------- zoom / pan ----------------
	onMount(() => {
		zoomBehavior = d3zoom<SVGSVGElement, unknown>()
			.scaleExtent([0.5, 8])
			.filter((ev) => !ev.button && ev.type !== 'dblclick')
			.on('zoom', (ev) => (viewer.zoom = ev.transform));
		select(svg).call(zoomBehavior).on('dblclick.zoom', null);
	});
	const resetZoom = () => select(svg).call(zoomBehavior.transform, zoomIdentity);
	const zoomBy = (k: number) => select(svg).call(zoomBehavior.scaleBy, k);
	const isFramed = $derived(viewer.zoom.k === 1 && !viewer.zoom.x && !viewer.zoom.y);
	const zoomActions = $derived([
		{ label: 'Acercar', hint: 'rueda', icon: Plus, run: () => zoomBy(1.4), disabled: false },
		{ label: 'Alejar', hint: 'rueda', icon: Minus, run: () => zoomBy(1 / 1.4), disabled: false },
		{ label: 'Encuadrar', hint: '', icon: Maximize, run: resetZoom, disabled: isFramed }
	]);

	// ---------------- edición de secciones ----------------
	const editing = $derived(viewer.editing && idx ? (idx.elementById.get(viewer.editing.id) ?? null) : null);
	const hovered = $derived(
		viewer.hoverId !== null && idx && !viewer.editing ? (idx.elementById.get(viewer.hoverId) ?? null) : null
	);

	function apply(scope: Scope, section: { b: number; h: number }) {
		if (!editing || !idx) return;
		building.setSection(elementsInScope(idx.elements, editing, scope), section);
		viewer.editing = null;
		onedit();
	}
	function reset() {
		if (!editing) return;
		building.clearSection([editing.id]);
		viewer.editing = null;
		onedit();
	}
	const editorPos = $derived(
		viewer.editing
			? { x: Math.min(viewer.editing.x + 12, width - 272), y: Math.min(viewer.editing.y + 12, height - 230) }
			: null
	);
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && (viewer.editing = null)} />

<div
	class="relative min-h-0 flex-1 overflow-hidden bg-surface bg-[radial-gradient(circle,var(--color-grid)_1px,transparent_1px)] bg-size-[20px_20px]"
	bind:clientWidth={width}
	bind:clientHeight={height}
>
	<!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions -->
	<svg
		bind:this={svg}
		{width}
		{height}
		role="application"
		tabindex="0"
		class="block cursor-grab touch-none focus-visible:outline-none active:cursor-grabbing"
		aria-label="Pórtico: arrastra para mover, rueda para zoom, clic en un elemento para editarlo"
		onclick={() => (viewer.editing = null)}
		onkeydown={(e) => e.key === 'Escape' && (viewer.editing = null)}
	>
		<defs>
			<pattern id="soil-dots" width="23" height="19" patternUnits="userSpaceOnUse">
				<rect x="4" y="6" width="2" height="2" fill="currentColor" />
				<rect x="15" y="14" width="2" height="2" fill="currentColor" />
			</pattern>
		</defs>
		<g bind:this={g.ground}></g>
		<g bind:this={g.footings}></g>
		<g bind:this={g.frame}></g>
		<g bind:this={g.diagram}></g>
		<g bind:this={g.deformed}></g>
		<g bind:this={g.labels}></g>
		<g bind:this={g.loads}></g>
		<g bind:this={g.motion}></g>
		<g bind:this={g.hit}></g>
	</svg>

	{#if analysis.loading}
		<div class="absolute inset-x-0 top-0 z-4 h-[3px] overflow-hidden" aria-hidden="true">
			<div class="h-full w-[35%] animate-slide rounded-[3px] bg-blue"></div>
		</div>
	{/if}
	{#if title}<Legend {title} utilization={viewer.view === 'utilization'} signs={!!forceKind} />{/if}
	{#if !r && analysis.loading}
		<p class="absolute inset-0 flex items-center justify-center gap-2 text-muted-foreground">
			<Spinner /> Analizando…
		</p>
	{/if}

	<Tooltip.Root>
		<Tooltip.Trigger>
			{#snippet child({ props })}
				<div
					{...props}
					class="absolute top-3 right-[52px] flex h-8 items-center gap-2.5 rounded-md border bg-card px-2.5"
				>
					<Label for="scale" class="eyebrow text-[10.5px] text-ink-faint">Escala</Label>
					<Slider id="scale" type="single" bind:value={viewer.scale} min={0.2} max={3} step={0.1} class="w-[84px]" />
					<output for="scale" class="min-w-8 font-mono text-[11.5px] font-medium text-ink-2">
						{viewer.scale.toFixed(1)}×
					</output>
				</div>
			{/snippet}
		</Tooltip.Trigger>
		<Tooltip.Content side="bottom">Exageración de la deformada y los diagramas</Tooltip.Content>
	</Tooltip.Root>

	<ButtonGroup orientation="vertical" aria-label="Zoom" class="absolute top-3 right-3 bg-card">
		{#each zoomActions as a (a.label)}
			<Tooltip.Root>
				<Tooltip.Trigger>
					{#snippet child({ props })}
						<Button
							{...props}
							variant="outline"
							size="icon-sm"
							aria-label={a.label}
							onclick={a.run}
							disabled={a.disabled}
						>
							<a.icon />
						</Button>
					{/snippet}
				</Tooltip.Trigger>
				<Tooltip.Content side="left">
					{a.label}
					{#if a.hint}<Kbd>{a.hint}</Kbd>{/if}
				</Tooltip.Content>
			</Tooltip.Root>
		{/each}
	</ButtonGroup>

	{#if hovered && idx}
		<ElementTooltip el={hovered} member={idx.members.get(hovered.id)!} x={pointer.x} y={pointer.y} />
	{/if}
	{#if editing && editorPos}
		{#key editing.id}
			<SectionEditor
				el={editing}
				x={editorPos.x}
				y={editorPos.y}
				onapply={apply}
				onreset={reset}
				onclose={() => (viewer.editing = null)}
			/>
		{/key}
	{/if}
</div>
