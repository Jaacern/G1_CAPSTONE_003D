"""Rate limiting por IP (DevSecOps).

Contexto de la auditoria de seguridad (jaacern, 2026-11), hallazgos F3 y F4:
la API no tenia ningun limitador, de modo que login, refresh, la vinculacion
de dispositivos por codigo de 6 digitos, el SOS y los servicios de IA/voz
quedaban abiertos a fuerza bruta y a abuso de recursos (costo por token del
proveedor de IA incluido). El codigo de error RATE_LIMITED ya existia en
errors.py pero nada lo disparaba.

Se usa SlowAPI con clave por IP de origen. El almacenamiento es en memoria, que
alcanza para un unico worker (el caso de la demo y del despliegue actual detras
de Cloudflare). Si manana se corre con varios workers o replicas, el conteo
deja de ser global: hay que mover `storage_uri` a Redis para que el limite sea
consistente entre procesos. Queda anotado a proposito, porque un limitador que
cada worker cuenta por separado es una falsa sensacion de seguridad.

Nota sobre la IP de origen: detras de un proxy/tunel (Cloudflare), la IP que ve
la app es la del proxy salvo que se lea X-Forwarded-For. get_remote_address usa
request.client.host; si se despliega tras proxy, configurar el proxy para
propagar la IP real o derivar la clave de la cabecera de confianza. No se
confia en X-Forwarded-For por defecto porque es falsificable si el proxy no la
sanea (se elevaria el limite simplemente rotando la cabecera).
"""
import ipaddress
from functools import lru_cache

from slowapi import Limiter
from starlette.requests import Request

from app.config import get_settings


# ---------------------------------------------------------------------------
# IP real del cliente detras del tunel (auditoria de cierre, 2026-11)
# ---------------------------------------------------------------------------
# EL PROBLEMA
#   En la VM, todo el trafico entra por cloudflared, que esta en la misma red
#   de Docker. request.client.host es entonces SIEMPRE la IP del contenedor
#   del tunel. Con la clave por IP de antes, los limites eran globales: diez
#   logins por minuto para TODA la plataforma. Bastaba un script para dejar a
#   todas las familias sin poder entrar, y el registro de accesos (RNF-14)
#   guardaba la misma IP para todos.
#
# EL ARREGLO
#   Se lee la IP real de la cabecera que pone Cloudflare (CF-Connecting-IP,
#   o en su defecto el ultimo salto de X-Forwarded-For), pero SOLO si la
#   conexion viene de una red declarada como proxy de confianza
#   (RATE_LIMIT_TRUSTED_PROXIES). Desde cualquier otro origen la cabecera se
#   ignora, porque cualquiera la puede escribir: confiar en ella sin mirar
#   quien la manda permitiria saltarse el limite rotando su valor.
#
#   Sin la variable el comportamiento es el de siempre, asi que desarrollo y
#   pruebas no cambian.


@lru_cache
def _redes_de_confianza() -> tuple:
    redes = []
    for parte in get_settings().rate_limit_trusted_proxies.split(","):
        parte = parte.strip()
        if not parte:
            continue
        try:
            redes.append(ipaddress.ip_network(parte, strict=False))
        except ValueError:
            print(f"[ratelimit] red de confianza invalida, se ignora: {parte!r}")
    return tuple(redes)


def _ip_valida(valor: str | None) -> str | None:
    if not valor:
        return None
    valor = valor.strip()
    try:
        return str(ipaddress.ip_address(valor))
    except ValueError:
        return None


def ip_cliente(request: Request) -> str:
    """IP de quien hizo la peticion, atravesando solo proxies de confianza."""
    par = request.client.host if request.client else None
    redes = _redes_de_confianza()
    if par and redes:
        try:
            ip_par = ipaddress.ip_address(par)
        except ValueError:
            ip_par = None
        if ip_par is not None and any(ip_par in red for red in redes):
            real = _ip_valida(request.headers.get("cf-connecting-ip"))
            if real is None:
                xff = request.headers.get("x-forwarded-for") or ""
                saltos = [s for s in (x.strip() for x in xff.split(",")) if s]
                real = _ip_valida(saltos[-1]) if saltos else None
            if real is not None:
                return real
    return par or "desconocida"


def ip_para_registro(request: Request | None) -> str | None:
    """La misma IP, o None si no es una direccion valida (columna inet)."""
    if request is None:
        return None
    return _ip_valida(ip_cliente(request))


# Limite global suave: ultima linea de defensa para cualquier endpoint que no
# declare uno propio. No reemplaza a los limites especificos de abajo.
limiter = Limiter(key_func=ip_cliente, default_limits=["240/minute"])

# Limites especificos de los endpoints sensibles. Se exponen como constantes
# para que el valor y su motivo vivan en un solo lugar y los tests puedan
# leerlos en vez de copiarlos.
#
# Los numeros buscan no estorbar al uso legitimo (una persona inicia sesion
# unas pocas veces, una cuidadora vincula un reloj de vez en cuando) y si
# cortar el barrido automatizado.
LIMIT_LOGIN = "10/minute"        # F4: fuerza bruta de credenciales.
LIMIT_REFRESH = "60/minute"      # rotacion normal; corta el abuso.
LIMIT_DEVICE_LINK = "12/minute"  # F1/F3: fuerza bruta del codigo de 6 digitos.
# Canje del codigo de invitacion al circulo de cuidado (6 digitos). Cubre
# /invitations/accept y /auth/register, que tambien acepta el codigo: sin
# limite en las dos puertas, cerrar una sola no serviria de nada.
LIMIT_INVITE_CODE = "12/minute"
# Recuperar contrasena (RF-05). El codigo es de 6 digitos, asi que el limite
# por IP es una segunda barrera ademas del tope de intentos por codigo. Pedir
# el codigo tambien se limita: cada pedido es un correo que sale.
LIMIT_PASSWORD_RECOVERY = "5/minute"
LIMIT_PASSWORD_RESET = "10/minute"
LIMIT_SOS = "20/minute"          # evita spam de alertas criticas.
LIMIT_AI = "20/minute"           # IA/voz: tienen costo por uso del proveedor.
