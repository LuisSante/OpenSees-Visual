import { describe, expect, it } from 'vitest';
import { building } from './building.svelte';

describe('BuildingStore: secciones editadas', () => {
	it('cuenta, envía y descarta las secciones al cambiar la malla', () => {
		building.setSection([17], { b: 0.45, h: 0.5 });
		expect(building.overrideCount).toBe(1);
		expect(building.toRequest().sections?.overrides).toEqual({ 17: { b: 0.45, h: 0.5 } });

		building.form.geometry.stories = 5; // cambia la malla: los ids ya no valen
		expect(building.toRequest().sections?.overrides).toEqual({});
		expect(building.overrideCount).toBe(0);

		// regresión: tras vaciarse, el contador debe seguir reaccionando a nuevas ediciones
		building.setSection([3], { b: 0.5, h: 0.5 });
		expect(building.overrideCount).toBe(1);
		building.clearAll();
		expect(building.overrideCount).toBe(0);
		building.form.geometry.stories = 4;
	});
});
