<script lang="ts">
	let { label, checked = $bindable() }: { label: string; checked: boolean } = $props();
</script>

<label class="flex cursor-pointer items-center justify-between text-[13px] text-ink-2">
	<span>{label}</span>
	<input type="checkbox" bind:checked class="peer sr-only" />
	<i
		aria-hidden="true"
		class="relative h-5 w-[34px] rounded-full bg-rule-strong transition-colors peer-checked:bg-ink peer-focus-visible:outline-[1.5px] peer-focus-visible:outline-offset-2 peer-focus-visible:outline-blue
		       after:absolute after:top-0.5 after:left-0.5 after:size-4 after:rounded-full after:bg-white after:shadow-[0_1px_2px_#0002] after:transition-transform after:content-[''] peer-checked:after:translate-x-3.5"
	></i>
</label>
