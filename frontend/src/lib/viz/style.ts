/** Paleta y reglas visuales compartidas por todas las capas (misma paleta que app.css). */
import type { CheckStatus } from '$lib/api/types';
import type { ElementGeom } from '$lib/domain/geometry';
import type { Projection } from './projection';

export const palette = {
	ink: '#1b1b1f',
	muted: '#6a6a73',
	faint: '#9d9da6',
	baseline: '#8c8c95',
	rule: '#e5e3dd',
	ruleStrong: '#cbc9c1',
	sunken: '#f1f0ec',
	blue: '#3f6ea3',
	blueSoft: '#dbe6f1',
	teal: '#2c8c82',
	tealSoft: '#d3e9e5',
	amber: '#c68314',
	amberSoft: '#f5e6c9',
	red: '#c23127',
	redSoft: '#f4dbd7',
	mauve: '#a97a72'
} as const;

export const color = {
	ink: palette.ink,
	muted: palette.muted,
	struct: palette.ink,
	faint: palette.ruleStrong,
	accent: palette.blue,
	edited: palette.mauve,
	deformed: palette.blue,
	positive: 'rgba(63, 110, 163, 0.20)',
	negative: 'rgba(194, 49, 39, 0.18)',
	wind: palette.teal,
	seismic: palette.amber,
	fail: palette.red,
	failFill: palette.redSoft,
	footing: palette.ruleStrong
} as const;

export const statusColor: Record<CheckStatus, string> = {
	ok: palette.teal,
	warn: palette.amber,
	fail: palette.red,
	na: palette.muted
};

export const UTILIZATION_BANDS = [
	{ max: 0.5, color: '#9cc9c3', label: '< 50 %' },
	{ max: 0.8, color: palette.teal, label: '50–80 %' },
	{ max: 1.0, color: palette.amber, label: '80–100 %' },
	{ max: Infinity, color: palette.red, label: '> 100 %' }
] as const;

export const utilizationColor = (u: number) => UTILIZATION_BANDS.find((b) => u <= b.max)!.color;

/** Grosor de línea proporcional al peralte real, acotado para que siempre sea legible. */
export const memberWidth = (e: ElementGeom, p: Projection) => Math.max(2, Math.min(24, e.h * p.k * 0.4));
