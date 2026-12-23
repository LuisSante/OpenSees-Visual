<script lang="ts">
	import type { SoilKey, SoilOut } from '$lib/api/types';
	let { value = $bindable(), soils }: { value: SoilKey; soils: SoilOut[] } = $props();
	const short = (name: string) => name.split(' (')[0];
	const detail = (s: SoilOut) => (s.allowable_bearing ? `q adm ${s.allowable_bearing} kPa` : 'sin deformación');
</script>

<div class="grid" role="radiogroup" aria-label="Tipo de suelo">
	{#each soils as s (s.key)}
		<button
			type="button"
			role="radio"
			aria-checked={value === s.key}
			onclick={() => (value = s.key as SoilKey)}
			class="grid chip h-auto grid-cols-[10px_1fr_auto] items-center gap-[9px] px-2 py-[5px] text-left"
		>
			<i class="size-2.5 rounded-full shadow-[inset_0_0_0_1px_rgb(0_0_0/0.15)]" style:background={s.color}></i>
			<span>{short(s.name)}</span>
			<span class="font-mono text-[11px] font-normal text-ink-faint">{detail(s)}</span>
		</button>
	{/each}
</div>
