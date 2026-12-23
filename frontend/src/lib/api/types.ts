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
export type ExposureKey = NonNullable<NonNullable<NonNullable<AnalysisRequest['loads']>['wind']>['exposure']>;
export type CheckStatus = CheckOut['status'];
