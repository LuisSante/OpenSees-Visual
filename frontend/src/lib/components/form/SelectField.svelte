<script lang="ts" generics="T extends string">
	let { label, value = $bindable(), options }: {
		label: string; value: T; options: { value: T; label: string }[];
	} = $props();
	const id = `s-${Math.random().toString(36).slice(2, 9)}`;
</script>

<div class="field">
	<label for={id}>{label}</label>
	<select {id} bind:value>
		{#each options as o (o.value)}<option value={o.value}>{o.label}</option>{/each}
	</select>
</div>

<style>
	.field { display: grid; grid-template-columns: 1fr 1.6fr; align-items: center; gap: 10px; }
	label { font-size: 13px; color: var(--ink-2); }
	select {
		height: 32px; min-width: 0; padding: 0 28px 0 9px; border: 1px solid var(--line-strong); border-radius: var(--radius-sm);
		background: var(--panel) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M4 6l4 4 4-4' fill='none' stroke='%2398a2b3' stroke-width='1.8'/%3E%3C/svg%3E") no-repeat right 8px center / 14px;
		appearance: none; font-weight: 500;
	}
	select:focus { outline: 0; border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
</style>
