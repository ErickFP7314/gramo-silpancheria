/** Logo de Gramo: silpancho humeante en plato con borde brasa (public/logo.png). */
export function Logo({ size = 30 }: { size?: number }) {
  return (
    <img
      src="./logo.png"
      alt=""
      aria-hidden="true"
      width={size}
      height={size}
      className="inline-block shrink-0 rounded-[22%]"
      style={{ width: size, height: size }}
    />
  )
}
