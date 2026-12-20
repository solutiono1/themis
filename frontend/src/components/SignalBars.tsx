/**
 * Full-bleed architectural vertical signal-bar motif inspired by Reference Image 2 & 7.
 * Represents cryptographic digest density & multi-subnet Bittensor telemetry.
 */
export function SignalBars({ height = 160 }: { height?: number }) {
  const count = 210;
  const bars = Array.from({ length: count }, (_, i) => {
    const wave =
      0.32 +
      0.28 * Math.sin(i * 0.14) +
      0.24 * Math.cos(i * 0.43 + 0.9) +
      0.16 * Math.sin(i * 1.19);
    const barH = Math.max(10, Math.min(98, Math.round(wave * 100)));
    const opacity = i % 7 === 0 ? 0.85 : i % 3 === 0 ? 0.52 : 0.25;
    const isBronze = i % 23 === 0;
    return { x: i * 6, h: barH, opacity, fill: isBronze ? "#9A5B1A" : "#141413" };
  });

  return (
    <svg
      viewBox={`0 0 ${count * 6} 100`}
      preserveAspectRatio="none"
      style={{ height: `${height}px` }}
      className="w-full block select-none pointer-events-none"
      aria-hidden="true"
    >
      {bars.map((b, idx) => (
        <rect
          key={idx}
          x={b.x}
          y={100 - b.h}
          width="1.9"
          height={b.h}
          fill={b.fill}
          fillOpacity={b.opacity}
        />
      ))}
    </svg>
  );
}
