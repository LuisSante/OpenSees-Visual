<script lang="ts">
	let { label, a = $bindable(), b = $bindable(), step = 0.05 }: {
		label: string; a: number; b: number; step?: number;
	} = $props();
</script>

<label>
	<span>{label}</span>
	<input type="number" bind:value={a} {step} aria-label="{label} (1)" />
	<input type="number" bind:value={b} {step} aria-label="{label} (2)" />
</label>

<style>
	label { display: grid; grid-template-columns: 1fr 60px 60px; align-items: center; gap: 6px; margin-bottom: 6px; font-size: 13px; }
	input { width: 100%; padding: 4px 6px; border: 1px solid var(--line); border-radius: 6px; text-align: right; }
</style>
