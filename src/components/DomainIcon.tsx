import {
  Aperture,
  Atom,
  BookOpen,
  Boxes,
  Cpu,
  Gauge,
  Globe,
  Grid3x3,
  Orbit,
  Radiation,
  Sigma,
  Sparkles,
  Telescope,
  Waves,
  Wind,
  Zap,
} from 'lucide-react';

const ICON_MAP: Record<
  string,
  React.ComponentType<{ className?: string; 'aria-hidden'?: boolean | 'true' | 'false' }>
> = {
  Atom,
  Radiation,
  Orbit,
  Telescope,
  Waves,
  Grid3x3,
  Cpu,
  Aperture,
  Zap,
  Wind,
  Boxes,
  Globe,
  Sigma,
  Sparkles,
  Gauge,
  BookOpen,
};

export function DomainIcon({ name, className = 'w-4 h-4' }: { name: string; className?: string }) {
  const Icon = ICON_MAP[name] || Atom;
  return <Icon className={className} aria-hidden="true" />;
}
