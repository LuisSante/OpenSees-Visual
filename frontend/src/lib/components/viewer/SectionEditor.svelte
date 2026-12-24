<script lang="ts">
	import { untrack } from 'svelte';
	import X from '@lucide/svelte/icons/x';
	import { Badge } from '$lib/components/ui/badge';
	import { Button } from '$lib/components/ui/button';
	import * as Card from '$lib/components/ui/card';
	import * as Field from '$lib/components/ui/field';
	import * as InputGroup from '$lib/components/ui/input-group';
	import { Kbd } from '$lib/components/ui/kbd';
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

	// copia inicial editable: el editor se vuelve a montar al elegir otro elemento
	let b = $state(untrack(() => el.b));
	let h = $state(untrack(() => el.h));
	const noun = $derived(el.kind === 'beam' ? 'vigas' : 'columnas');
	const fields = [
		{ key: 'b', label: 'Ancho b' },
		{ key: 'h', label: 'Peralte h' }
	] as const;
</script>

<Card.Root
	size="sm"
	class="absolute z-3 w-[300px] gap-3 border-rule-strong py-3 shadow-lg"
	style="left: {x}px; top: {y}px"
	role="dialog"
	aria-label="Editar sección"
>
	<Card.Header class="grid-cols-[1fr_auto] items-center px-3.5">
		<Card.Title class="eyebrow">
			{el.kind === 'beam' ? 'Viga' : 'Columna'}
			{el.id} · piso {el.story}
		</Card.Title>
		<Card.Action class="flex items-center gap-1.5 self-center">
			{#if el.overridden}<Badge class="bg-mauve text-white">editada</Badge>{/if}
			<Button variant="ghost" size="icon-xs" aria-label="Cerrar" onclick={onclose}><X /></Button>
		</Card.Action>
	</Card.Header>

	<Card.Content class="gap-1.5 px-3.5">
		{#each fields as f (f.key)}
			<Field.Field orientation="horizontal" class="gap-2">
				<Field.Label for="sec-{f.key}" class="text-[13px] font-normal text-ink-2">{f.label}</Field.Label>
				<InputGroup.Root class="h-8 w-28 flex-none shadow-none">
					{#if f.key === 'b'}
						<InputGroup.Input
							id="sec-b"
							type="number"
							step="0.05"
							bind:value={b}
							class="text-right text-[13px] md:text-[13px]"
						/>
					{:else}
						<InputGroup.Input
							id="sec-h"
							type="number"
							step="0.05"
							bind:value={h}
							class="text-right text-[13px] md:text-[13px]"
						/>
					{/if}
					<InputGroup.Addon align="inline-end">
						<InputGroup.Text class="text-[11.5px] font-normal text-ink-faint">m</InputGroup.Text>
					</InputGroup.Addon>
				</InputGroup.Root>
			</Field.Field>
		{/each}
	</Card.Content>

	<Card.Footer class="grid grid-cols-2 gap-1.5 px-3.5">
		<Button size="sm" onclick={() => onapply('one', { b, h })}>Solo este</Button>
		<Button size="sm" onclick={() => onapply('story', { b, h })}>Las {noun} del piso</Button>
		<Button size="sm" variant="secondary" onclick={() => onapply('kind', { b, h })}>Todas las {noun}</Button>
		<Button size="sm" variant="outline" onclick={onreset} disabled={!el.overridden}>Restaurar</Button>
		<p class="col-span-2 flex items-center justify-center gap-1 text-[11px] text-ink-faint">
			<Kbd>Esc</Kbd> para cerrar
		</p>
	</Card.Footer>
</Card.Root>
