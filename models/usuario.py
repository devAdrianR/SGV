from dataclasses import dataclass


@dataclass
class Usuario:
    id: int
    usuario: str
    nombre: str
    rol: str
    activo: bool = True
