/** Campo de desplazamientos a dibujar según la vista activa (estático, modo o instante del sismo). */
import type { AnalysisResponse, TimeHistoryOut } from '$lib/api/types';
import type { ModelIndex, Vec3 } from './geometry';

export interface DisplacementField {
	U: Map<number, Vec3>;
	/** factor de amplificación visual */
	factor: number;
	/** sumar la flecha propia de la carga uniforme (solo con gravedad aplicada) */
	withLoad: boolean;
	title: string;
}

/** Fracción de la dimensión del edificio que ocupa el desplazamiento máximo dibujado. */
const TARGET = { deformed: 0.06, mode: 0.1, seismic: 0.12 } as const;
const MIN_VISUAL_PERIOD = 0.4; // s: los modos rápidos se animan más lento para que se aprecien

const maxAbs = (vs: Iterable<Vec3>) => {
	let m = 0;
	for (const v of vs) m = Math.max(m, Math.abs(v[0]), Math.abs(v[1]));
	return m || 1;
};

const peakCache = new WeakMap<TimeHistoryOut, number>();
function seismicPeak(th: TimeHistoryOut): number {
	let p = peakCache.get(th);
	if (p === undefined) {
		p = 0;
		for (const fr of th.frames) for (const v of fr) p = Math.max(p, Math.abs(v[0]));
		peakCache.set(th, (p ||= 1));
	}
	return p;
}

export function frameIndex(th: TimeHistoryOut, time: number): number {
	return Math.min(th.times.length - 1, Math.max(0, Math.floor(time / th.frame_dt)));
}

const toMap = (rec: Record<string, number[]>) => new Map(Object.entries(rec).map(([k, v]) => [Number(k), v as Vec3]));

export function fieldForView(
	view: string,
	r: AnalysisResponse,
	idx: ModelIndex,
	time: number,
	userScale: number
): DisplacementField | null {
	if (view === 'deformed') {
		const U = toMap(r.static.displacements);
		const um = maxAbs(U.values());
		const factor = ((TARGET.deformed * idx.extent) / um) * userScale;
		return {
			U,
			factor,
			withLoad: true,
			title: `Deformada × ${factor.toFixed(0)}  ·  u máx = ${(um * 1000).toFixed(2)} mm`
		};
	}
	if (view.startsWith('mode-')) {
		const mode = r.modes.find((m) => `mode-${m.number}` === view);
		if (!mode) return null;
		const amp = Math.sin((Math.PI * time) / Math.max(mode.period, MIN_VISUAL_PERIOD));
		const shape = toMap(mode.shape);
		const factor = ((TARGET.mode * idx.extent) / maxAbs(shape.values())) * userScale;
		const U = new Map([...shape].map(([k, v]) => [k, v.map((c) => c * amp) as Vec3]));
		return {
			U,
			factor,
			withLoad: false,
			title: `Modo ${mode.number}  ·  T = ${mode.period.toFixed(3)} s  ·  f = ${mode.frequency.toFixed(2)} Hz  (animación ralentizada)`
		};
	}
	if (view === 'seismic' && r.time_history) {
		const th = r.time_history;
		const k = frameIndex(th, time);
		const U = new Map(th.node_ids.map((id, n) => [id, th.frames[k][n] as Vec3]));
		const factor = ((TARGET.seismic * idx.extent) / seismicPeak(th)) * userScale;
		return {
			U,
			factor,
			withLoad: true,
			title: `${th.record_name}  ·  PGA ${th.pga.toFixed(2)} g  ·  deformada × ${factor.toFixed(0)}`
		};
	}
	return null;
}
