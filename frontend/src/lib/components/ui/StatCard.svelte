<script lang="ts">
	import type { CheckStatus } from '$lib/api/types';

	let {
		label,
		value,
		unit = '',
		detail = '',
		status = 'na'
	}: {
		label: string;
		value: string;
		unit?: string;
		detail?: string;
		status?: CheckStatus;
	} = $props();

	const badge: Record<CheckStatus, string> = { ok: 'cumple', warn: 'cerca del límite', fail: 'no cumple', na: '' };
	const dot: Record<CheckStatus, string> = { ok: 'bg-teal', warn: 'bg-amber', fail: 'bg-red', na: '' };
	const tone: Record<CheckStatus, string> = { ok: '', warn: 'text-amber', fail: 'text-red', na: '' };
</script>

<div class="min-w-0 panel px-3 pt-[9px] pb-2.5">
	<div class="flex items-baseline justify-between gap-1.5">
		<span class="eyebrow text-[10.5px] whitespace-nowrap">{label}</span>
		{#if badge[status]}
			<span
				class={[
					'inline-flex items-center gap-[5px] text-[11px] whitespace-nowrap',
					status === 'fail' ? 'text-red' : 'text-ink-muted'
				]}
			>
				<i class={['size-[7px] rounded-full', dot[status]]}></i>{badge[status]}
			</span>
		{/if}
	</div>
	<div class={['mt-[3px] font-mono text-[21px] font-medium tracking-[-0.03em]', tone[status]]}>
		{value}{#if unit}<small class="ml-[5px] font-sans text-xs font-medium tracking-normal text-ink-muted">
				{unit}
			</small>{/if}
	</div>
	<div class="truncate text-[11.5px] text-ink-muted" title={detail}>{detail}</div>
</div>
