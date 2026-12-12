from dataclasses import dataclass


@dataclass
class Cliente:
    id: int
    nombre: str
    documento: str
    telefono: str
    correo: str = ''
