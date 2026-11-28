/**
 * Foto de un plato o insumo para reconocerlo de un vistazo. Las fotos están en public/fotos/<id>.jpg
 * (Wikimedia Commons, licencias libres; créditos en public/fotos/CREDITOS.md). El nombre siempre
 * acompaña a la foto, por eso el alt es vacío. Si falta la foto, se oculta sin romper la fila.
 */
export function Foto({ id, size = 44, anillo = 'var(--cobalto)' }: { id: string; size?: number; anillo?: string }) {
  return (
    <img
      src={`./fotos/${id}.jpg`}
      alt=""
      aria-hidden="true"
      loading="lazy"
      width={size}
      height={size}
      onError={(e) => {
        e.currentTarget.style.visibility = 'hidden'
      }}
      className="shrink-0 rounded-full bg-esmalte-2 object-cover"
      style={{ width: size, height: size, boxShadow: `0 0 0 3px ${anillo}` }}
    />
  )
}
