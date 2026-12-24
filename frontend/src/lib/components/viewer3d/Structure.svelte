<script lang="ts">
	/**
	 * Barras (cajas con su sección real, instanciadas), losas, zapatas y modelo sin deformar.
	 * Las posiciones se recalculan en cada cuadro solo cuando hay animación (modos o sismo).
	 */
	import { T, useTask, useThrelte } from '@threlte/core';
	import type { IntersectionEvent } from '@threlte/extras';
	import {
		BoxGeometry,
		BufferAttribute,
		BufferGeometry,
		DoubleSide,
		InstancedMesh,
		Matrix4,
		MeshStandardMaterial,
		type Mesh
	} from 'three';
	import type { Analysis3DResponse } from '$lib/api/types';
	import {
		autoAmplification,
		displaced,
		displacementField,
		indexFrame,
		memberMatrix,
		seismicField,
		seismicPeak,
		slabGrid,
		toThree,
		type Vec3
	} from '$lib/domain/frame3d';
	import { cssColor, KIND_TOKEN, utilizationColor3D } from '$lib/viz/palette3d';
	import { viewer3d } from '$lib/state/viewer3d.svelte';

	let { result }: { result: Analysis3DResponse } = $props();

	const PERIOD_S = 1.6; // duración visual de un ciclo modal
	const FOOTING_DEPTH = 0.6;

	const index = $derived(indexFrame(result));
	const SEISMIC_FRACTION = 0.06; // el mayor desplazamiento del registro se dibuja como 6 % de la altura

	const th = $derived(result.time_history);
	const field = $derived(displacementField(result, viewer3d.mode));
	const amplification = $derived.by(() => {
		if (viewer3d.view === 'model') return 0;
		if (viewer3d.seismic && th) {
			const peak = seismicPeak(result, th);
			return peak > 0 ? ((SEISMIC_FRACTION * index.height) / peak) * viewer3d.scale : 0;
		}
		return autoAmplification(field, index.height) * viewer3d.scale;
	});
	const grid = $derived(slabGrid(result));
	const utilization = $derived(new Map(result.static.members.map((m) => [m.id, m.utilization])));

	const box = new BoxGeometry(1, 1, 1);
	const memberMaterial = new MeshStandardMaterial({ roughness: 0.75, metalness: 0 });
	const slabMaterial = new MeshStandardMaterial({
		color: cssColor('blue-soft'),
		transparent: true,
		opacity: 0.35,
		side: DoubleSide,
		depthWrite: false
	});

	let members = $state<InstancedMesh>();
	const slabMeshes: Mesh[] = $state([]);
	const { invalidate } = useThrelte();

	let phase = 0;
	const matrix = new Matrix4();

	function update() {
		const factor = viewer3d.mode === null ? amplification : amplification * Math.sin((2 * Math.PI * phase) / PERIOD_S);
		const current = viewer3d.seismic && th ? seismicField(result, th, viewer3d.time) : field;
		const pos = (id: number): Vec3 => displaced(index, current, id, factor);
		if (members) {
			index.elements.forEach((e, k) => members!.setMatrixAt(k, memberMatrix(e, pos(e.node_i), pos(e.node_j), matrix)));
			members.instanceMatrix.needsUpdate = true;
			members.computeBoundingSphere();
		}
		grid.levels.forEach((ids, level) => {
			const attr = slabMeshes[level]?.geometry.getAttribute('position') as BufferAttribute | undefined;
			if (!attr) return;
			ids.forEach((id, k) => attr.setXYZ(k, ...pos(id)));
			attr.needsUpdate = true;
			slabMeshes[level].geometry.computeVertexNormals();
		});
		invalidate();
	}

	// modos: animación continua mientras se reproduce
	useTask(
		(delta) => {
			phase += delta;
			update();
		},
		{ running: () => viewer3d.mode !== null && viewer3d.playing }
	);

	// sismo: el reloj avanza y vuelve a empezar al final; el $effect de abajo redibuja
	useTask(
		(delta) => {
			const end = th?.times.at(-1) ?? 0;
			const t = viewer3d.time + delta * viewer3d.speed;
			viewer3d.time = t > end ? 0 : t;
		},
		{ running: () => viewer3d.seismic && viewer3d.playing && !!th }
	);

	// estática, cambio de datos o nuevo instante del sismo (también al saltar desde el gráfico)
	$effect(() => {
		void [index, field, amplification, members, slabMeshes.length, viewer3d.seismic && viewer3d.time];
		update();
	});

	// colores: por utilización o por tipo, y resaltado del elemento bajo el puntero
	$effect(() => {
		const mesh = members;
		if (!mesh) return;
		const hover = cssColor('blue');
		index.elements.forEach((e, k) => {
			const c =
				e.id === viewer3d.hoverId
					? hover
					: viewer3d.colorBy === 'utilization'
						? utilizationColor3D(utilization.get(e.id) ?? 0)
						: cssColor(KIND_TOKEN[e.kind]);
			mesh.setColorAt(k, c);
		});
		if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
		invalidate();
	});

	function slabGeometry(ids: number[]): BufferGeometry {
		const g = new BufferGeometry();
		g.setAttribute('position', new BufferAttribute(new Float32Array(ids.length * 3), 3));
		g.setIndex(grid.indices);
		return g;
	}

	// modelo sin deformar como líneas finas, de referencia
	const ghost = $derived.by(() => {
		const pts: number[] = [];
		for (const e of index.elements) pts.push(...index.base.get(e.node_i)!, ...index.base.get(e.node_j)!);
		const g = new BufferGeometry();
		g.setAttribute('position', new BufferAttribute(new Float32Array(pts), 3));
		return g;
	});

	const footing = $derived(result.model.footing);
	const allowable = $derived(result.model.soil.allowable_bearing);
	const footings = $derived(
		result.static.footings.map((f) => {
			const n = result.model.nodes.find((n) => n.id === f.node_id)!;
			return {
				id: f.node_id,
				position: toThree(n.x, n.y, -FOOTING_DEPTH / 2),
				color: allowable ? utilizationColor3D(f.max_pressure / allowable) : cssColor('rule-strong')
			};
		})
	);
	const ink = cssColor('ink-faint');
</script>

{#key index.elements.length}
	<T.InstancedMesh
		args={[box, memberMaterial, index.elements.length]}
		bind:ref={members}
		onpointermove={(e: IntersectionEvent<PointerEvent>) => {
			e.stopPropagation();
			if (e.instanceId === undefined) return;
			viewer3d.hoverId = index.elements[e.instanceId]?.id ?? null;
			viewer3d.pointer = { x: e.nativeEvent.offsetX, y: e.nativeEvent.offsetY };
		}}
		onpointerleave={() => {
			viewer3d.hoverId = null;
			viewer3d.pointer = null;
		}}
	/>
{/key}

{#if viewer3d.slabs}
	{#key grid}
		{#each grid.levels as ids, level (level)}
			<T.Mesh geometry={slabGeometry(ids)} material={slabMaterial} bind:ref={slabMeshes[level]} />
		{/each}
	{/key}
{/if}

{#if viewer3d.ghost && amplification > 0}
	<T.LineSegments geometry={ghost}>
		<T.LineBasicMaterial color={ink} transparent opacity={0.55} />
	</T.LineSegments>
{/if}

{#each footings as f (f.id)}
	<T.Mesh position={f.position}>
		<T.BoxGeometry args={[footing.width, FOOTING_DEPTH, footing.length]} />
		<T.MeshStandardMaterial color={f.color} roughness={0.9} />
	</T.Mesh>
{/each}
