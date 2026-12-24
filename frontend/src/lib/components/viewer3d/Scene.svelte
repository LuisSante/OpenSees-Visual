<script lang="ts">
	import { T } from '@threlte/core';
	import { Grid, interactivity, OrbitControls } from '@threlte/extras';
	import type { PerspectiveCamera } from 'three';
	import type { OrbitControls as OrbitControlsImpl } from 'three/examples/jsm/controls/OrbitControls.js';
	import type { Analysis3DResponse } from '$lib/api/types';
	import { indexFrame, type Vec3 } from '$lib/domain/frame3d';
	import { cssColor } from '$lib/viz/palette3d';
	import Structure from './Structure.svelte';

	let { result, frameNonce }: { result: Analysis3DResponse; frameNonce: number } = $props();

	interactivity();

	let camera = $state<PerspectiveCamera>();
	let controls = $state<OrbitControlsImpl>();
	const index = $derived(indexFrame(result));

	/** Vista en perspectiva desde la esquina frontal derecha, a una distancia que encuadra el edificio. */
	function frame() {
		if (!camera || !controls) return;
		const [cx, cy, cz] = index.center;
		const d = Math.hypot(index.size.x, index.size.y, index.size.z) * 1.75;
		const position: Vec3 = [cx + d * 0.55, cy + d * 0.32, cz + d * 0.77];
		camera.position.set(...position);
		controls.target.set(cx, cy, cz);
		controls.update();
	}

	// encuadrar con el primer resultado y cada vez que se pida
	$effect(() => {
		void [frameNonce, camera, controls];
		frame();
	});

	const soil = $derived(cssColor('sunken'));
	const gridSize = $derived(Math.max(index.size.x, index.size.y) * 3 + 20);
</script>

<T.PerspectiveCamera makeDefault fov={35} near={0.1} far={2000} bind:ref={camera}>
	<OrbitControls bind:ref={controls} enableDamping dampingFactor={0.12} maxPolarAngle={Math.PI * 0.495} />
</T.PerspectiveCamera>

<T.AmbientLight intensity={1.6} />
<T.HemisphereLight args={['#ffffff', '#d8d4cc', 0.9]} />
<T.DirectionalLight position={[30, 60, 40]} intensity={1.4} />

<Grid
	position.y={-0.002}
	gridSize={[gridSize, gridSize]}
	position.x={index.center[0]}
	position.z={index.center[2]}
	cellSize={1}
	sectionSize={5}
	cellColor={cssColor('grid')}
	sectionColor={cssColor('rule-strong')}
	backgroundColor={soil}
	backgroundOpacity={0.6}
	fadeDistance={gridSize * 0.6}
	fadeStrength={1.5}
/>

<Structure {result} />
