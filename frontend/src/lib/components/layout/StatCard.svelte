<script lang="ts">
	import type { CheckStatus } from '$lib/api/types';
	import { Badge } from '$lib/components/ui/badge';
	import * as Card from '$lib/components/ui/card';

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
	const badgeTone: Record<CheckStatus, string> = {
		ok: 'bg-teal-soft text-teal',
		warn: 'bg-amber-soft text-amber',
		fail: 'bg-red-soft text-red',
		na: ''
	};
	const valueTone: Record<CheckStatus, string> = { ok: '', warn: 'text-amber', fail: 'text-red', na: '' };
</script>

<Card.Root size="sm" class="min-w-0 gap-0.5 px-3 pt-[9px] pb-2.5">
	<div class="flex items-center justify-between gap-1.5">
		<span class="eyebrow text-[10.5px] whitespace-nowrap">{label}</span>
		{#if badge[status]}
			<Badge class={['h-[18px] px-1.5 text-[10.5px]', badgeTone[status]]}>{badge[status]}</Badge>
		{/if}
	</div>
	<div class={['font-mono text-[21px] font-medium tracking-[-0.03em]', valueTone[status]]}>
		{value}{#if unit}<small class="ml-[5px] font-sans text-xs font-medium tracking-normal text-ink-muted">
				{unit}
			</small>{/if}
	</div>
	<div class="truncate text-[11.5px] text-ink-muted" title={detail}>{detail}</div>
</Card.Root>
