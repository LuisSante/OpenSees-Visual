export const fixed = (v: number, d = 1) => (Number.isFinite(v) ? v.toFixed(d) : '—');
export const pct = (v: number, d = 0) => `${fixed(v * 100, d)} %`;
export const cm = (m: number) => (m * 100).toFixed(0);
export const sectionLabel = (b: number, h: number) => `${cm(b)}×${cm(h)}`;
