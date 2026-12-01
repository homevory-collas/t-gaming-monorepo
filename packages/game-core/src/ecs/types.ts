/**
 * ECS Type Definitions
 */

export type EntityId = number & { readonly __brand: unique symbol }
export type ComponentId = number & { readonly __brand: unique symbol }
export type ArchetypeId = string & { readonly __brand: unique symbol }
export type SystemId = string & { readonly __brand: unique symbol }

export interface ComponentType<T = unknown> {
  id: ComponentId
  name: string
  schema: ComponentSchema<T>
  size: number
  defaultValue: T
}

export interface ComponentSchema<T> {
  parse: (data: unknown) => T
  serialize: (data: T) => unknown
}

export interface Archetype {
  id: ArchetypeId
  componentIds: ComponentId[]
  entities: EntityId[]
  tables: Map<ComponentId, unknown[]>
}

export interface WorldConfig {
  maxEntities: number
  initialArchetypeCapacity: number
}

export interface QueryResult {
  entities: EntityId[]
  components: Map<ComponentId, unknown[]>
  count: number
}

export interface SystemContext {
  world: World
  deltaTime: number
  fixedTime: number
  frame: number
}

export interface SystemPriority {
  phase: 'pre' | 'main' | 'post'
  order: number
}

export interface SchedulerConfig {
  fixedTimestep: number
  maxSubSteps: number
}

// Branding helpers
export function entityId(id: number): EntityId { return id as EntityId }
export function componentId(id: number): ComponentId { return id as ComponentId }
export function archetypeId(id: string): ArchetypeId { return id as ArchetypeId }
export function systemId(id: string): SystemId { return id as SystemId }