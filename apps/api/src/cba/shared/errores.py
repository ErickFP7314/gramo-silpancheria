"""Error de negocio con el formato de la API: {"error": {codigo, mensaje, detalle}}."""


class ErrorDeDominio(Exception):
    def __init__(
        self, codigo: str, mensaje: str, detalle: dict | None = None, status: int = 422
    ):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.detalle = detalle or {}
        self.status = status
