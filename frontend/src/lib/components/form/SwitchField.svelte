<script lang="ts">
	import * as Field from '$lib/components/ui/field';
	import { Switch } from '$lib/components/ui/switch';

	let { label, checked = $bindable() }: { label: string; checked: boolean } = $props();
	const id = `w-${Math.random().toString(36).slice(2, 9)}`;
</script>

<Field.Field orientation="horizontal" class="gap-2.5">
	<Field.Label for={id} class="text-[13px] font-normal text-ink-2">{label}</Field.Label>
	<Switch {id} bind:checked />
</Field.Field>
