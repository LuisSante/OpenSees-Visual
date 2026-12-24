/**
 * Colores para Three.js tomados de los tokens del tema (app.css), igual que las capas D3:
 * cambiar un color en @theme cambia también la escena 3D.
 */
import { Color } from 'three';
import type { Element3DKind } from '$lib/api/types';

export function cssColor(token: string): Color {
	const value = getComputedStyle(document.documentElement).getPropertyValue(`--color-${token}`).trim();
	return new Color(value || '#888888');
}

/** Bandas de utilización: las mismas que la vista 2D (UTILIZATION_BANDS en style.ts). */
export function utilizationColor3D(u: number): Color {
	return cssColor(u <= 0.5 ? 'teal-light' : u <= 0.8 ? 'teal' : u <= 1 ? 'amber' : 'red');
}

export const KIND_TOKEN: Record<Element3DKind, string> = {
	column: 'ink-2',
	beam_x: 'blue',
	beam_y: 'mauve'
};
