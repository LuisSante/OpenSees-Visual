<script lang="ts">
	import type { SectionIn } from '$lib/api/types';
	import type { ElementGeom } from '$lib/domain/geometry';

	export type Scope = 'one' | 'story' | 'kind';
	let { el, x, y, onapply, onreset, onclose }: {
		el: ElementGeom; x: number; y: number;
		onapply: (scope: Scope, section: SectionIn) => void; onreset: () => void; onclose: () => void;
	} = $props();

	let b = $state(el.b);
	let h = $state(el.h);
	const noun = $derived(el.kind === 'beam' ? 'vigas' : 'columnas');
</script>

<div class="editor" style:left="{x}px" style:top="{y}px" role="dialog" aria-label="Editar sección">
	<h3 class="eyebrow">{el.kind === 'beam' ? 'Viga' : 'Columna'} {el.id} · piso {el.story}</h3>
	<label>b [m] <input type="number" step="0.05" bind:value={b} /></label>
	<label>h [m] <input type="number" step="0.05" bind:value={h} /></label>
	<div class="grid">
		<button class="pri" onclick={() => onapply('one', { b, h })}>Solo este</button>
		<button class="pri" onclick={() => onapply('story', { b, h })}>Las {noun} del piso</button>
		<button onclick={() => onapply('kind', { b, h })}>Todas las {noun}</button>
		<button onclick={onreset} disabled={!el.overridden}>Restaurar</button>
		<button class="wide" onclick={onclose}>Cerrar</button>
	</div>
</div>

<style>
	.editor {
		position: absolute; z-index: 3; width: 268px; padding: 12px 14px 14px; background: var(--panel);
		border: 1px solid var(--line-strong); border-radius: var(--radius-lg); box-shadow: var(--shadow-lg);
	}
	h3 { margin: 0 0 10px; }
	label { display: grid; grid-template-columns: 1fr 96px; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 13px; color: var(--ink-2); }
	input { height: 30px; padding: 0 8px; border: 1px solid var(--line-strong); border-radius: var(--radius-sm); text-align: right; background: var(--panel); }
	input:focus { outline: 0; border-color: var(--blue); }
	.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 10px; }
	button { height: 30px; border-radius: var(--radius-sm); border: 1px solid var(--line); background: var(--sunken); font-size: 12px; font-weight: 500; color: var(--ink-2); }
	button:hover:not(:disabled) { border-color: var(--line-strong); color: var(--ink); }
	button:disabled { opacity: 0.45; }
	.pri { background: var(--ink); border-color: var(--ink); color: #fff; }
	.pri:hover:not(:disabled) { background: #000; color: #fff; }
	.wide { grid-column: span 2; background: transparent; }
</style>
