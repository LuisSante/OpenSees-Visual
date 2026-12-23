/**
 * Paleta de las capas D3. Los colores NO se repiten aquí: son referencias a los tokens
 * del tema de Tailwind (@theme en app.css), así que cambiar un color allí cambia el dibujo.
 * Por eso las capas aplican color con `.style()` (CSS acepta var()), nunca con `.attr()`.
 */
import type { CheckStatus } from '$lib/api/types';
import type { ElementGeom } from '$lib/domain/geometry';
import type { Projection } from './projection';

const token = (name: string) => `var(--color-${name})`;
const tint = (name: string, pct: number) => `color-mix(in srgb, ${token(name)} ${pct}%, transparent)`;

export const color = {
	ink: token('ink'),
	muted: token('ink-muted'),
	faint: token('ink-faint'),
	struct: token('ink'),
	rule: token('rule'),
	ruleStrong: token('rule-strong'),
	break: token('break'),
	surface: token('surface'),
	accent: token('blue'),
	edited: token('mauve'),
	deformed: token('blue'),
	positive: tint('blue', 20),
	negative: tint('red', 18),
	wind: token('teal'),
	seismic: token('amber'),
	roof: token('blue'),
	fail: token('red'),
	failFill: token('red-soft'),
	footing: token('rule-strong')
} as const;

export const statusColor: Record<CheckStatus, string> = {
	ok: token('teal'),
	warn: token('amber'),
	fail: token('red'),
	na: token('ink-muted')
};

export const UTILIZATION_BANDS = [
	{ max: 0.5, color: token('teal-light'), label: '< 50 %' },
	{ max: 0.8, color: token('teal'), label: '50–80 %' },
	{ max: 1.0, color: token('amber'), label: '80–100 %' },
	{ max: Infinity, color: token('red'), label: '> 100 %' }
] as const;

export const utilizationColor = (u: number) => UTILIZATION_BANDS.find((b) => u <= b.max)!.color;

/** Grosor de línea proporcional al peralte real, acotado para que siempre sea legible. */
export const memberWidth = (e: ElementGeom, p: Projection) => Math.max(2, Math.min(24, e.h * p.k * 0.4));
