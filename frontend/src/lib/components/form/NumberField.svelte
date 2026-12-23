<script lang="ts">
	let { label, value = $bindable(), step = 1, min, max }: {
		label: string; value: number; step?: number; min?: number; max?: number;
	} = $props();
</script>

<label>
	<span>{label}</span>
	<input type="number" bind:value {step} {min} {max} />
</label>

<style>
	label { display: grid; grid-template-columns: 1fr 104px; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 13px; }
	input { width: 100%; padding: 4px 6px; border: 1px solid var(--line); border-radius: 6px; text-align: right; }
</style>
