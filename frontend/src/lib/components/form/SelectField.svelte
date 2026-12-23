<script lang="ts" generics="T extends string">
	let {
		label,
		value = $bindable(),
		options
	}: {
		label: string;
		value: T;
		options: { value: T; label: string }[];
	} = $props();
	const id = `s-${Math.random().toString(36).slice(2, 9)}`;
</script>

<div class="grid grid-cols-[1fr_1.6fr] items-center gap-2.5">
	<label for={id} class="text-[13px] text-ink-2">{label}</label>
	<div class="relative field-box">
		<select
			{id}
			bind:value
			class="h-full min-w-0 flex-1 appearance-none bg-transparent pr-7 pl-2.5 text-[13px] outline-none"
		>
			{#each options as o (o.value)}<option value={o.value}>{o.label}</option>{/each}
		</select>
		<svg
			class="pointer-events-none absolute right-2 size-3.5 fill-none stroke-ink-faint stroke-[1.8]"
			viewBox="0 0 16 16"
			aria-hidden="true"
		>
			<path d="M4 6l4 4 4-4" />
		</svg>
	</div>
</div>
