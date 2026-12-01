/**
 * ECS (Entity-Component-System) Core
 *
 * Architecture:
 * - World: Archetype-based storage, fast iteration
 * - Entity: Opaque handle, component access via world
 * - Component: Plain data, schema validation via valibot
 * - System: Query-based, priority-ordered, fixed timestep
 * - Query: Archetype matching, cached results
 * - Scheduler: System ordering, parallelization hints
 */

export { World } from './World'
export { Entity } from './Entity'
export { Component, defineComponent } from './Component'
export { System, SystemContext } from './System'
export { Query, QueryBuilder } from './Query'
export { Scheduler, SystemPriority } from './Scheduler'

// Types
export type {
  ComponentType,
  ComponentSchema,
  EntityId,
  ArchetypeId,
  WorldConfig,
} from './types'