/**
 * Platform Target Types for Multi-Platform Deployment
 * Supports: PC, PlayStation, VR (Meta Quest, PSVR2, Apple Vision Pro), Mobile, Web
 */

export type PlatformTarget = 
  | 'pc-windows'
  | 'pc-macos'
  | 'pc-linux'
  | 'playstation5'
  | 'playstation4'
  | 'meta-quest-2'
  | 'meta-quest-3'
  | 'meta-quest-pro'
  | 'psvr2'
  | 'apple-vision-pro'
  | 'ios'
  | 'android'
  | 'web-gl'
  | 'web-gpu';

export interface PlatformCapabilities {
  target: PlatformTarget;
  graphicsAPI: 'DirectX12' | 'Vulkan' | 'Metal' | 'OpenGL' | 'WebGL2' | 'WebGPU';
  maxTextureSize: number;
  computeShaders: boolean;
  rayTracing: boolean;
  vrSupport: VRSupportLevel;
  inputTypes: InputType[];
  storeRequirements: StoreRequirement[];
}

export type VRSupportLevel = 'none' | 'seated' | 'room-scale' | 'hand-tracking' | 'eye-tracking' | 'full-body';

export type InputType = 
  | 'keyboard-mouse'
  | 'gamepad'
  | 'touch'
  | 'motion-controller'
  | 'hand-tracking'
  | 'eye-tracking'
  | 'voice';

export interface StoreRequirement {
  platform: PlatformTarget;
  certification: string[];
  maxBuildSize: string;
  requiredFeatures: string[];
}

export const PLATFORM_CAPABILITIES: Record<PlatformTarget, PlatformCapabilities> = {
  'pc-windows': {
    target: 'pc-windows',
    graphicsAPI: 'DirectX12',
    maxTextureSize: 16384,
    computeShaders: true,
    rayTracing: true,
    vrSupport: 'room-scale',
    inputTypes: ['keyboard-mouse', 'gamepad', 'motion-controller'],
    storeRequirements: [
      { platform: 'pc-windows', certification: ['Steamworks'], maxBuildSize: 'Unlimited', requiredFeatures: ['Achievements', 'Cloud Saves'] }
    ]
  },
  'pc-macos': {
    target: 'pc-macos',
    graphicsAPI: 'Metal',
    maxTextureSize: 16384,
    computeShaders: true,
    rayTracing: true,
    vrSupport: 'none',
    inputTypes: ['keyboard-mouse', 'gamepad'],
    storeRequirements: [
      { platform: 'pc-macos', certification: ['Apple Notarization'], maxBuildSize: 'Unlimited', requiredFeatures: ['Game Center'] }
    ]
  },
  'pc-linux': {
    target: 'pc-linux',
    graphicsAPI: 'Vulkan',
    maxTextureSize: 16384,
    computeShaders: true,
    rayTracing: true,
    vrSupport: 'room-scale',
    inputTypes: ['keyboard-mouse', 'gamepad', 'motion-controller'],
    storeRequirements: [
      { platform: 'pc-linux', certification: ['Steam Deck Verified'], maxBuildSize: 'Unlimited', requiredFeatures: ['Proton Compatibility'] }
    ]
  },
  'playstation5': {
    target: 'playstation5',
    graphicsAPI: 'Vulkan',
    maxTextureSize: 16384,
    computeShaders: true,
    rayTracing: true,
    vrSupport: 'room-scale',
    inputTypes: ['gamepad', 'motion-controller'],
    storeRequirements: [
      { platform: 'playstation5', certification: ['PS5 Certification', 'TRC Compliance'], maxBuildSize: '100GB', requiredFeatures: ['Trophies', 'Activities', 'Game Help', 'Adaptive Triggers', 'Haptic Feedback', '3D Audio'] }
    ]
  },
  'playstation4': {
    target: 'playstation4',
    graphicsAPI: 'Vulkan',
    maxTextureSize: 8192,
    computeShaders: true,
    rayTracing: false,
    vrSupport: 'seated',
    inputTypes: ['gamepad', 'motion-controller'],
    storeRequirements: [
      { platform: 'playstation4', certification: ['PS4 Certification', 'TRC Compliance'], maxBuildSize: '50GB', requiredFeatures: ['Trophies', 'Share Button', 'Remote Play'] }
    ]
  },
  'meta-quest-2': {
    target: 'meta-quest-2',
    graphicsAPI: 'Vulkan',
    maxTextureSize: 4096,
    computeShaders: true,
    rayTracing: false,
    vrSupport: 'room-scale',
    inputTypes: ['motion-controller', 'hand-tracking', 'voice'],
    storeRequirements: [
      { platform: 'meta-quest-2', certification: ['Meta Quest Store Review'], maxBuildSize: '2GB (apk)', requiredFeatures: ['Guardian', 'Passthrough', 'Hand Tracking'] }
    ]
  },
  'meta-quest-3': {
    target: 'meta-quest-3',
    graphicsAPI: 'Vulkan',
    maxTextureSize: 4096,
    computeShaders: true,
    rayTracing: false,
    vrSupport: 'room-scale',
    inputTypes: ['motion-controller', 'hand-tracking', 'eye-tracking', 'voice'],
    storeRequirements: [
      { platform: 'meta-quest-3', certification: ['Meta Quest Store Review'], maxBuildSize: '2GB (apk)', requiredFeatures: ['Guardian', 'Color Passthrough', 'Hand Tracking', 'Eye Tracking', 'Depth Sensor'] }
    ]
  },
  'meta-quest-pro': {
    target: 'meta-quest-pro',
    graphicsAPI: 'Vulkan',
    maxTextureSize: 4096,
    computeShaders: true,
    rayTracing: false,
    vrSupport: 'room-scale',
    inputTypes: ['motion-controller', 'hand-tracking', 'eye-tracking', 'voice', 'face-tracking'],
    storeRequirements: [
      { platform: 'meta-quest-pro', certification: ['Meta Quest Store Review'], maxBuildSize: '2GB (apk)', requiredFeatures: ['Guardian', 'Color Passthrough', 'Hand Tracking', 'Eye Tracking', 'Face Tracking', 'Depth Sensor'] }
    ]
  },
  'psvr2': {
    target: 'psvr2',
    graphicsAPI: 'Vulkan',
    maxTextureSize: 8192,
    computeShaders: true,
    rayTracing: true,
    vrSupport: 'room-scale',
    inputTypes: ['motion-controller', 'eye-tracking', 'haptic-feedback'],
    storeRequirements: [
      { platform: 'psvr2', certification: ['PS5 Certification', 'PSVR2 TRC'], maxBuildSize: '100GB', requiredFeatures: ['Eye Tracking', 'Foveated Rendering', 'Haptic Feedback', 'Adaptive Triggers', '3D Audio', 'See-Through View'] }
    ]
  },
  'apple-vision-pro': {
    target: 'apple-vision-pro',
    graphicsAPI: 'Metal',
    maxTextureSize: 8192,
    computeShaders: true,
    rayTracing: true,
    vrSupport: 'full-body',
    inputTypes: ['hand-tracking', 'eye-tracking', 'voice', 'gesture'],
    storeRequirements: [
      { platform: 'apple-vision-pro', certification: ['App Store Review', 'visionOS Compliance'], maxBuildSize: 'Unlimited', requiredFeatures: ['Spatial Input', 'Eye Tracking', 'Hand Tracking', 'Passthrough', 'Spatial Audio', 'Personas'] }
    ]
  },
  'ios': {
    target: 'ios',
    graphicsAPI: 'Metal',
    maxTextureSize: 8192,
    computeShaders: true,
    rayTracing: false,
    vrSupport: 'none',
    inputTypes: ['touch', 'gamepad'],
    storeRequirements: [
      { platform: 'ios', certification: ['App Store Review'], maxBuildSize: '2GB (initial) + On-Demand', requiredFeatures: ['Game Center', 'Metal', 'ARKit'] }
    ]
  },
  'android': {
    target: 'android',
    graphicsAPI: 'Vulkan',
    maxTextureSize: 8192,
    computeShaders: true,
    rayTracing: false,
    vrSupport: 'none',
    inputTypes: ['touch', 'gamepad', 'motion-controller'],
    storeRequirements: [
      { platform: 'android', certification: ['Play Console Review'], maxBuildSize: '2GB (initial) + Play Asset Delivery', requiredFeatures: ['Google Play Games', 'Vulkan', 'ARCore'] }
    ]
  },
  'web-gl': {
    target: 'web-gl',
    graphicsAPI: 'WebGL2',
    maxTextureSize: 4096,
    computeShaders: false,
    rayTracing: false,
    vrSupport: 'seated',
    inputTypes: ['keyboard-mouse', 'gamepad', 'touch'],
    storeRequirements: [
      { platform: 'web-gl', certification: ['None'], maxBuildSize: '500MB (recommended)', requiredFeatures: ['WebGL2', 'WASM', 'IndexedDB'] }
    ]
  },
  'web-gpu': {
    target: 'web-gpu',
    graphicsAPI: 'WebGPU',
    maxTextureSize: 8192,
    computeShaders: true,
    rayTracing: false,
    vrSupport: 'room-scale',
    inputTypes: ['keyboard-mouse', 'gamepad', 'touch', 'motion-controller'],
    storeRequirements: [
      { platform: 'web-gpu', certification: ['None'], maxBuildSize: '1GB (recommended)', requiredFeatures: ['WebGPU', 'WASM', 'WebXR', 'IndexedDB'] }
    ]
  }
};

export function getPlatformCapability(target: PlatformTarget): PlatformCapabilities {
  return PLATFORM_CAPABILITIES[target];
}

export function getVRPlatforms(): PlatformTarget[] {
  return Object.entries(PLATFORM_CAPABILITIES)
    .filter(([_, caps]) => caps.vrSupport !== 'none')
    .map(([target]) => target as PlatformTarget);
}

export function getConsolePlatforms(): PlatformTarget[] {
  return ['playstation5', 'playstation4'] as PlatformTarget[];
}

export function getPCPlatforms(): PlatformTarget[] {
  return ['pc-windows', 'pc-macos', 'pc-linux'] as PlatformTarget[];
}

export function getMobilePlatforms(): PlatformTarget[] {
  return ['ios', 'android'] as PlatformTarget[];
}

export function getWebPlatforms(): PlatformTarget[] {
  return ['web-gl', 'web-gpu'] as PlatformTarget[];
}
