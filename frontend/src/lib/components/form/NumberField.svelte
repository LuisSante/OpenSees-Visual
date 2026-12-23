<script lang="ts">
	let { label, value = $bindable(), unit = '', step = 1, min, max, hint = '' }: {
		label: string; value: number; unit?: string; step?: number; min?: number; max?: number; hint?: string;
	} = $props();
	const id = `f-${Math.random().toString(36).slice(2, 9)}`;
</script>

<div class="field">
	<label for={id} title={hint}>{label}</label>
	<div class="box">
		<input {id} type="number" bind:value {step} {min} {max} />
		{#if unit}<span class="unit">{unit}</span>{/if}
	</div>
</div>

<style>
	.field { display: grid; grid-template-columns: 1fr 128px; align-items: center; gap: 10px; }
	label { font-size: 13px; color: var(--ink-2); }
	.box {
		display: flex; align-items: center; height: 32px; border: 1px solid var(--line-strong); border-radius: var(--radius-sm);
		background: var(--panel); transition: border-color 0.12s, box-shadow 0.12s;
	}
	.box:focus-within { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
	input { flex: 1; min-width: 0; border: 0; outline: 0; background: transparent; padding: 0 8px; text-align: right; font-weight: 500; }
	input::-webkit-inner-spin-button { opacity: 0.4; }
	.unit { padding: 0 9px 0 2px; font-size: 12px; color: var(--muted); white-space: nowrap; }
</style>
