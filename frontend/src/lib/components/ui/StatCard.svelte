<script lang="ts">
	import type { CheckStatus } from '$lib/api/types';

	let { label, value, detail = '', status = 'na' }: {
		label: string; value: string; detail?: string; status?: CheckStatus;
	} = $props();
</script>

<div class="card">
	<div class="label">{label}</div>
	<div class="value {status}">{value}</div>
	<div class="detail">{detail}</div>
</div>

<style>
	.card { background: var(--panel); padding: 9px 14px; min-width: 0; }
	.label { color: var(--muted); font-size: 12px; }
	.value { font-size: 19px; font-weight: 600; font-variant-numeric: tabular-nums; }
	.detail { font-size: 11.5px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
	.ok { color: var(--ok); } .warn { color: var(--warn); } .fail { color: var(--fail); }
</style>
