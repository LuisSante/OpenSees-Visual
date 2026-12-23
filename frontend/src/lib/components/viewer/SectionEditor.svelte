<script lang="ts">
	import type { SectionIn } from '$lib/api/types';
	import type { ElementGeom } from '$lib/domain/geometry';

	export type Scope = 'one' | 'story' | 'kind';
	let {
		el,
		x,
		y,
		onapply,
		onreset,
		onclose
	}: {
		el: ElementGeom;
		x: number;
		y: number;
		onapply: (scope: Scope, section: SectionIn) => void;
		onreset: () => void;
		onclose: () => void;
	} = $props();

	let b = $state(el.b);
	let h = $state(el.h);
	const noun = $derived(el.kind === 'beam' ? 'vigas' : 'columnas');
</script>

<div
	class="absolute z-3 w-[268px] rounded-lg border border-rule-strong bg-surface px-3.5 pt-3 pb-3.5 shadow-lg"
	style:left="{x}px"
	style:top="{y}px"
	role="dialog"
	aria-label="Editar sección"
>
	<h3 class="mb-2.5 eyebrow">{el.kind === 'beam' ? 'Viga' : 'Columna'} {el.id} · piso {el.story}</h3>
	<label class="mb-1.5 grid grid-cols-[1fr_96px] items-center gap-2 text-[13px] text-ink-2">
		b [m] <input
			class="h-[30px] rounded border border-rule-strong bg-surface px-2 text-right outline-none focus:border-blue"
			type="number"
			step="0.05"
			bind:value={b}
		/>
	</label>
	<label class="mb-1.5 grid grid-cols-[1fr_96px] items-center gap-2 text-[13px] text-ink-2">
		h [m] <input
			class="h-[30px] rounded border border-rule-strong bg-surface px-2 text-right outline-none focus:border-blue"
			type="number"
			step="0.05"
			bind:value={h}
		/>
	</label>
	<div class="mt-2.5 grid grid-cols-2 gap-1.5">
		<button
			class="h-[30px] rounded border border-ink bg-ink text-xs font-medium text-white hover:bg-black"
			onclick={() => onapply('one', { b, h })}
		>
			Solo este
		</button>
		<button
			class="h-[30px] rounded border border-ink bg-ink text-xs font-medium text-white hover:bg-black"
			onclick={() => onapply('story', { b, h })}
		>
			Las {noun} del piso
		</button>
		<button
			class="h-[30px] rounded border border-rule bg-sunken text-xs font-medium text-ink-2 enabled:hover:border-rule-strong enabled:hover:text-ink disabled:opacity-45"
			onclick={() => onapply('kind', { b, h })}
		>
			Todas las {noun}
		</button>
		<button
			class="h-[30px] rounded border border-rule bg-sunken text-xs font-medium text-ink-2 enabled:hover:border-rule-strong enabled:hover:text-ink disabled:opacity-45"
			onclick={onreset}
			disabled={!el.overridden}
		>
			Restaurar
		</button>
		<button
			class="col-span-2 h-[30px] rounded border border-rule text-xs font-medium text-ink-2 hover:border-rule-strong hover:text-ink"
			onclick={onclose}
		>
			Cerrar
		</button>
	</div>
</div>
