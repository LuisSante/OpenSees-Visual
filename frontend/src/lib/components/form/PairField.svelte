<script lang="ts">
	let { label, a = $bindable(), b = $bindable(), unit = 'm', step = 0.05 }: {
		label: string; a: number; b: number; unit?: string; step?: number;
	} = $props();
</script>

<div class="field">
	<span class="label">{label}</span>
	<div class="pair">
		<input type="number" bind:value={a} {step} aria-label="{label}: primera dimensión" />
		<span class="x">×</span>
		<input type="number" bind:value={b} {step} aria-label="{label}: segunda dimensión" />
		<span class="unit">{unit}</span>
	</div>
</div>

<style>
	.field { display: grid; grid-template-columns: 1fr 128px; align-items: center; gap: 10px; }
	.label { font-size: 13px; color: var(--ink-2); }
	.pair:hover { border-color: var(--line-strong); }
	.pair {
		display: flex; align-items: center; height: 30px; border: 1px solid var(--line); border-radius: var(--radius-sm);
		background: var(--panel);
	}
	.pair:focus-within { border-color: var(--blue); }
	input { width: 0; flex: 1; border: 0; outline: 0; background: transparent; text-align: center; font-weight: 400; font-size: 13px; -moz-appearance: textfield; appearance: textfield; }
	input::-webkit-inner-spin-button { display: none; }
	.x { color: var(--subtle); font-size: 12px; }
	.unit { padding: 0 8px 0 2px; font-size: 11.5px; color: var(--subtle); }
</style>
