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
	.list { display: grid; gap: 4px; }
	button {
		display: grid; grid-template-columns: 14px 1fr auto; align-items: center; gap: 10px; text-align: left;
		padding: 7px 10px; border: 1px solid var(--line); border-radius: var(--radius-sm); background: var(--panel);
		transition: border-color 0.12s, background 0.12s;
	}
	button:hover { border-color: var(--line-strong); }
	button.on { border-color: var(--accent); background: var(--accent-soft); }
	i { width: 14px; height: 14px; border-radius: 4px; box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.12); }
	.name { font-size: 13px; font-weight: 500; }
	.detail { font-size: 11.5px; color: var(--muted); }
</style>
