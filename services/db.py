import os                          # leer variables de entorno
import oracledb                    # driver de Oracle
from dotenv import load_dotenv     # leer el archivo .env

load_dotenv()                      # carga los datos del .env


def conectar():                    # abre una conexión nueva
    return oracledb.connect(
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        dsn=os.getenv("DB_DSN"),
    )


if __name__ == "__main__":         # solo al probar este archivo
    with conectar() as conn:       # abre y cierra la conexión
        print("Conectado. Oracle", conn.version)