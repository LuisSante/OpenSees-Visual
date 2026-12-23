<script lang="ts">
	import type { CheckStatus } from '$lib/api/types';

	let { label, value, unit = '', detail = '', status = 'na' }: {
		label: string; value: string; unit?: string; detail?: string; status?: CheckStatus;
	} = $props();
	const badge: Record<CheckStatus, string> = { ok: 'cumple', warn: 'cerca del límite', fail: 'no cumple', na: '' };
</script>

<div class="card panel {status}">
	<div class="top">
		<span class="eyebrow">{label}</span>
		{#if badge[status]}<span class="badge"><i></i>{badge[status]}</span>{/if}
	</div>
	<div class="value mono">{value}{#if unit}<small>{unit}</small>{/if}</div>
	<div class="detail" title={detail}>{detail}</div>
</div>

<style>
	.card { padding: 9px 12px 10px; min-width: 0; }
	.top { display: flex; align-items: baseline; justify-content: space-between; gap: 6px; }
	.eyebrow { font-size: 10.5px; white-space: nowrap; }
	.badge { display: inline-flex; align-items: center; gap: 5px; font-size: 11px; color: var(--muted); white-space: nowrap; }
	.badge i { width: 7px; height: 7px; border-radius: 50%; }
	.ok .badge i { background: var(--ok); }
	.warn .badge i { background: var(--warn); }
	.fail .badge i { background: var(--fail); }
	.fail .badge { color: var(--fail); }
	.value { font-size: 21px; font-weight: 500; letter-spacing: -0.03em; margin-top: 3px; }
	.fail .value { color: var(--fail); }
	.warn .value { color: var(--warn); }
	small { font-family: var(--font); font-size: 12px; font-weight: 500; color: var(--muted); margin-left: 5px; letter-spacing: 0; }
	.detail { font-size: 11.5px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
</style>
