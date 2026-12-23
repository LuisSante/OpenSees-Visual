<script lang="ts">
	import type { SoilKey, SoilOut } from '$lib/api/types';
	let { value = $bindable(), soils }: { value: SoilKey; soils: SoilOut[] } = $props();
	const short = (name: string) => name.split(' (')[0];
	const detail = (s: SoilOut) => (s.allowable_bearing ? `q adm ${s.allowable_bearing} kPa` : 'sin deformación');
</script>

<div class="list" role="radiogroup" aria-label="Tipo de suelo">
	{#each soils as s (s.key)}
		<button type="button" role="radio" aria-checked={value === s.key} class:on={value === s.key} onclick={() => (value = s.key as SoilKey)}>
			<i style:background={s.color}></i>
			<span class="name">{short(s.name)}</span>
			<span class="detail">{detail(s)}</span>
		</button>
	{/each}
</div>

<style>
	.list { display: grid; }
	button {
		display: grid; grid-template-columns: 10px 1fr auto; align-items: center; gap: 9px; text-align: left;
		padding: 5px 8px; border: 0; border-radius: var(--radius-sm); background: transparent; color: var(--muted);
	}
	button:hover { color: var(--ink); }
	button.on { background: var(--sunken); color: var(--ink); }
	i { width: 10px; height: 10px; border-radius: 50%; box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.15); }
	.name { font-size: 13px; font-weight: 500; }
	.detail { font: 11px var(--font-mono); color: var(--subtle); }
</style>
