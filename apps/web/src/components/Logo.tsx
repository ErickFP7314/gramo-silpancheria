/** Plato esmaltado: disco cobalto con aro blanco y punto de yema (DESIGN.md, Navigation). */
export function Logo({ size = 30 }: { size?: number }) {
  return (
    <span
      aria-hidden="true"
      className="relative inline-block shrink-0 rounded-full bg-cobalto shadow-[inset_0_0_0_4px_var(--sobre-relleno)]"
      style={{ width: size, height: size }}
    >
      <span className="absolute left-1/2 top-1/2 size-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-yema" />
    </span>
  )
}
