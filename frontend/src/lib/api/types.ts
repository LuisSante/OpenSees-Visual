/**
 * Alias legibles sobre los tipos GENERADOS desde el OpenAPI del backend (schema.d.ts).
 * No editar schema.d.ts a mano: regenerar con `make types`.
 */
import type { components } from './schema';

type S = components['schemas'];

export type AnalysisRequest = S['AnalysisRequest'];
export type AnalysisResponse = S['AnalysisResponse'];
export type SectionIn = S['SectionIn'];
export type Catalog = S['CatalogOut'];
export type SoilOut = S['SoilOut'];
export type NodeOut = S['NodeOut'];
export type ElementOut = S['ElementOut'];
export type MemberOut = S['MemberOut'];
export type FootingOut = S['FootingOut'];
export type StoryForceOut = S['StoryForceOut'];
export type ModeOut = S['ModeOut'];
export type TimeHistoryOut = S['TimeHistoryOut'];
export type CheckOut = S['CheckOut'];
export type SummaryOut = S['SummaryOut'];

export type ElementKind = ElementOut['kind'];
export type LateralKind = NonNullable<NonNullable<AnalysisRequest['loads']>['lateral']>;
export type SoilKey = NonNullable<NonNullable<AnalysisRequest['foundation']>['soil']>;
export type UseKey = NonNullable<NonNullable<AnalysisRequest['loads']>['use']>;
export type SystemKey = NonNullable<NonNullable<NonNullable<AnalysisRequest['loads']>['seismic']>['system']>;
export type ZoneKey = NonNullable<NonNullable<NonNullable<AnalysisRequest['loads']>['seismic']>['zone']>;
export type SeismicOut = S['SeismicOut'];
export type CheckStatus = CheckOut['status'];

// Prototipo 3D
export type Analysis3DRequest = S['Analysis3DRequest'];
export type Analysis3DResponse = S['Analysis3DResponse'];
export type Element3DOut = S['Element3DOut'];
export type Node3DOut = S['Node3DOut'];
export type Mode3DOut = S['Mode3DOut'];
export type Member3DOut = S['Member3DOut'];
export type Element3DKind = Element3DOut['kind'];
export type Direction = NonNullable<NonNullable<Analysis3DRequest['loads']>['direction']>;
