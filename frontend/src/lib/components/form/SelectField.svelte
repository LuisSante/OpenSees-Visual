<script lang="ts" generics="T extends string">
	let { label, value = $bindable(), options }: {
		label: string; value: T; options: { value: T; label: string }[];
	} = $props();
</script>

<label>
	<span>{label}</span>
	<select bind:value>
		{#each options as o (o.value)}<option value={o.value}>{o.label}</option>{/each}
	</select>
</label>

<style>
	label { display: grid; grid-template-columns: 96px 1fr; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 13px; }
	select { width: 100%; padding: 4px 6px; border: 1px solid var(--line); border-radius: 6px; background: #fff; }
</style>
