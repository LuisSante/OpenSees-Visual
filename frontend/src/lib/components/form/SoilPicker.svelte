<script lang="ts">
	import type { SoilKey, SoilOut } from '$lib/api/types';
	import { Label } from '$lib/components/ui/label';
	import * as RadioGroup from '$lib/components/ui/radio-group';

	let { value = $bindable(), soils }: { value: SoilKey; soils: SoilOut[] } = $props();
	const short = (name: string) => name.split(' (')[0];
	const detail = (s: SoilOut) => (s.allowable_bearing ? `q adm ${s.allowable_bearing} kPa` : 'sin deformación');
</script>

<RadioGroup.Root
	aria-label="Tipo de suelo"
	class="gap-0.5"
	bind:value={() => value, (v) => v && (value = v as SoilKey)}
>
	{#each soils as s (s.key)}
		<Label
			class="flex cursor-pointer items-center gap-2.5 rounded-md px-2 py-[5px] text-[13px] font-medium text-ink-muted hover:text-ink has-data-checked:bg-muted has-data-checked:text-ink"
		>
			<RadioGroup.Item value={s.key} class="size-3.5" />
			<i class="size-2.5 flex-none rounded-full shadow-[inset_0_0_0_1px_rgb(0_0_0/0.15)]" style:background={s.color}
			></i>
			<span class="flex-1">{short(s.name)}</span>
			<span class="font-mono text-[11px] font-normal text-ink-faint">{detail(s)}</span>
		</Label>
	{/each}
</RadioGroup.Root>
