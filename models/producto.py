from dataclasses import dataclass


@dataclass
class Producto:
    id: int
    nombre: str
    categoria: str
    precio: float
    costo: float
    stock: int
    activo: bool = True
