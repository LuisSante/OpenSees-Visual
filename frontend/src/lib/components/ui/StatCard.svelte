<script lang="ts">
	import type { CheckStatus } from '$lib/api/types';

	let { label, value, unit = '', detail = '', status = 'na' }: {
		label: string; value: string; unit?: string; detail?: string; status?: CheckStatus;
	} = $props();
	const badge: Record<CheckStatus, string> = { ok: 'Cumple', warn: 'Cerca del límite', fail: 'No cumple', na: '' };
</script>

<div class="card {status}">
	<div class="top">
		<span class="label">{label}</span>
		{#if badge[status]}<span class="badge">{badge[status]}</span>{/if}
	</div>
	<div class="value">{value}{#if unit}<small>{unit}</small>{/if}</div>
	<div class="detail" title={detail}>{detail}</div>
</div>

<style>
	.card { position: relative; background: var(--panel); padding: 12px 16px 12px 18px; min-width: 0; }
	.card::before { content: ''; position: absolute; left: 0; top: 12px; bottom: 12px; width: 3px; border-radius: 0 3px 3px 0; background: transparent; }
	.ok::before { background: var(--ok); }
	.warn::before { background: var(--warn); }
	.fail::before { background: var(--fail); }
	.top { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
	.label { color: var(--muted); font-size: 12px; font-weight: 500; white-space: nowrap; }
	.badge { font-size: 10.5px; font-weight: 600; padding: 2px 7px; border-radius: 999px; white-space: nowrap; }
	.ok .badge { background: var(--ok-soft); color: var(--ok); }
	.warn .badge { background: var(--warn-soft); color: var(--warn); }
	.fail .badge { background: var(--fail-soft); color: var(--fail); }
	.value { font-size: 22px; font-weight: 600; letter-spacing: -0.01em; margin-top: 2px; }
	.fail .value { color: var(--fail); }
	small { font-size: 13px; font-weight: 500; color: var(--muted); margin-left: 4px; }
	.detail { font-size: 11.5px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
</style>
