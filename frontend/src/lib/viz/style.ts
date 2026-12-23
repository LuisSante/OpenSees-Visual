/** Paleta y reglas visuales compartidas por todas las capas. */
import type { CheckStatus } from '$lib/api/types';
import type { ElementGeom } from '$lib/domain/geometry';
import type { Projection } from './projection';

export const color = {
	ink: '#1d2430',
	muted: '#667085',
	struct: '#344054',
	faint: '#d0d5dd',
	accent: '#0f766e',
	edited: '#7c3aed',
	deformed: '#2563eb',
	positive: 'rgba(37, 99, 235, 0.22)',
	negative: 'rgba(220, 38, 38, 0.22)',
	wind: '#0284c7',
	seismic: '#b54708',
	fail: '#b91c1c',
	failFill: '#fecaca',
	footing: '#d0d5dd'
} as const;

export const statusColor: Record<CheckStatus, string> = {
	ok: '#15803d',
	warn: '#b45309',
	fail: '#b91c1c',
	na: '#667085'
};

export const UTILIZATION_BANDS = [
	{ max: 0.5, color: '#22c55e', label: '< 50 %' },
	{ max: 0.8, color: '#84cc16', label: '50–80 %' },
	{ max: 1.0, color: '#f59e0b', label: '80–100 %' },
	{ max: Infinity, color: '#dc2626', label: '> 100 %' }
] as const;

export const utilizationColor = (u: number) => UTILIZATION_BANDS.find((b) => u <= b.max)!.color;

/** Grosor de línea proporcional al peralte real, acotado para que siempre sea legible. */
export const memberWidth = (e: ElementGeom, p: Projection) => Math.max(2, Math.min(24, e.h * p.k * 0.4));
