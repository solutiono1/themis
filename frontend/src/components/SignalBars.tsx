/**
 * Signature architectural vertical signal-bar motif inspired by Reference Image 7.
 * Represents cryptographic digest density & multi-subnet Bittensor telemetry without AI slop.
 */
export function SignalBars({ height = 108 }: { height?: number }) {
  const count = 136;
  const bars = Array.from({ length: count }, (_, i) => {
    // Deterministic architectural wave envelope
    const wave =
      0.34 +
      0.26 * Math.sin(i * 0.23) +
      0.22 * Math.cos(i * 0.61 + 1.1) +
      0.18 * Math.sin(i * 1.43);
    const barH = Math.max(12, Math.min(96, Math.round(wave * 100)));
    const opacity = i % 7 === 0 ? 0.85 : i % 3 === 0 ? 0.55 : 0.28;
    const isBronze = i % 19 === 0;
    return { x: i * 9, h: barH, opacity, fill: isBronze ? "#9A5B1A" : "#141413" };
  });

  return (
    <svg
      viewBox={`0 0 ${count * 9} 100`}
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
          width="2.2"
          height={b.h}
          fill={b.fill}
          fillOpacity={b.opacity}
        />
      ))}
    </svg>
  );
}
