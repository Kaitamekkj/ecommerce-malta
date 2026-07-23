interface LogoProps {
  size?: number;
}

/** Versão vetorial da logo Malta: círculo preto, anel de glitter dourado,
 *  colmeia sutil ao fundo e assinatura em néon quente. */
export default function Logo({ size = 160 }: LogoProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 200 200"
      role="img"
      aria-label="Malta"
    >
      <defs>
        <radialGradient id="malta-inner" cx="50%" cy="42%" r="65%">
          <stop offset="0%" stopColor="#17171c" />
          <stop offset="100%" stopColor="#0a0a0d" />
        </radialGradient>
        <filter id="malta-glow" x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation="2.2" result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>

      <circle cx="100" cy="100" r="96" fill="url(#malta-inner)" />

      {/* anel de glitter: três voltas pontilhadas com brilhos distintos */}
      <circle cx="100" cy="100" r="90" fill="none" stroke="#8c6a1d" strokeWidth="7" strokeDasharray="1 5" strokeLinecap="round" />
      <circle cx="100" cy="100" r="88" fill="none" stroke="#d9a93f" strokeWidth="5" strokeDasharray="1 7" strokeLinecap="round" transform="rotate(13 100 100)" />
      <circle cx="100" cy="100" r="85" fill="none" stroke="#f5d97e" strokeWidth="3" strokeDasharray="1 9" strokeLinecap="round" transform="rotate(31 100 100)" />

      {/* colmeia sutil */}
      <g fill="none" stroke="#26262e" strokeWidth="2.5" opacity="0.75">
        <path d="M118 52l14-8 14 8v16l-14 8-14-8z" />
        <path d="M132 84l14-8 14 8v16l-14 8-14-8z" />
        <path d="M104 116l14-8 14 8v16l-14 8-14-8z" />
        <path d="M118 148l14-8 14 8v10" />
      </g>

      <text
        x="100"
        y="116"
        textAnchor="middle"
        fontFamily="'Great Vibes', cursive"
        fontSize="58"
        fill="#f7e27e"
        filter="url(#malta-glow)"
      >
        Malta
      </text>
    </svg>
  );
}
