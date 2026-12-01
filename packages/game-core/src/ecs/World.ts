/**
 * ECS World - Archetype-based storage for maximum iteration performance
 */
import {
  EntityId,
  ComponentId,
  ArchetypeId,
  ComponentType,
  Archetype,
  WorldConfig,
  QueryResult,
  entityId,
  componentId,
  archetypeId,
} from './types'

let nextComponentId = 0
const componentRegistry = new Map<string, ComponentType>()

export function registerComponent<T>(
  name: string,
  schema: ComponentType<T>['schema'],
  defaultValue: T
): ComponentType<T> {
  const id = componentId(nextComponentId++)
  const type: ComponentType<T> = { id, name, schema, size: 0, defaultValue }
  componentRegistry.set(name, type)
  return type
}

export function getComponentType(name: string): ComponentType | undefined {
  return componentRegistry.get(name)
}

export function getAllComponentTypes(): ComponentType[] {
  return Array.from(componentRegistry.values())
}