"""Controles que solo se encienden en produccion (AGECARE_ENV=production).

LAS CUENTAS DE DEMOSTRACION
    Las semillas de backend/sql crean cinco cuentas, una por rol, con la clave
    'agecare123', que esta escrita en el README y en los propios .sql. Una de
    ellas, administrador@agecare.cl, es personal de la empresa (is_staff) y
    abre el panel de administracion: desactivar cuentas, habilitar medicos,
    regalar suscripciones.

    Esas semillas no tienen forma de quedarse fuera de produccion: el
    contenedor de Postgres ejecuta TODA la carpeta sql/ al crear el volumen.
    El comentario de 947_cuentas_demo.sql dice "en produccion estas cuentas se
    borran antes de salir", pero nada lo hacia cumplir. Una base de produccion
    recien creada quedaba con un administrador de clave publica, alcanzable
    desde internet por el tunel.

COMO SE RECONOCEN
    Por el hash de su clave, no por el correo. El hash de una semilla esta
    publicado en el repositorio: cualquier cuenta que lo tenga usa una clave
    conocida (o crackeable sin limite de intentos, fuera de linea). Cuando
    el personal le cambia la clave a esa cuenta, el hash cambia y la cuenta
    vuelve a funcionar con normalidad. No se borra ni se modifica nada: solo se
    niega el acceso mientras la clave siga siendo la publica.

DONDE SE APLICA
    - Al iniciar sesion (auth.login): no se emiten tokens.
    - En cada peticion autenticada (deps.get_current_user): las sesiones que
      ya estaban abiertas antes de activar AGECARE_ENV tambien se cortan.
    - En el WebSocket del chat (chat.chat_websocket).
    - En la recuperacion de clave (auth.password_recovery): no se envia el
      codigo. Los correos de las semillas (@agecare.cl) no son buzones del
      equipo; quien recibiera ese correo desbloquearia la cuenta. La clave de
      una cuenta demo se cambia desde el panel o en la base.
    - Al arrancar la API: un aviso en el log con cuantas cuentas hay asi.

En desarrollo (el valor por defecto) no cambia nada: las pruebas y la demo
siguen entrando con agecare123.
"""
from __future__ import annotations

from sqlalchemy import text

from app.config import get_settings
from app.errors import ApiError

# Hashes bcrypt presentes en las semillas de backend/sql. Si se agrega una
# semilla con otro hash, se agrega aqui (test_produccion.py lo comprueba:
# recorre los .sql y falla si encuentra un hash que no esta en esta lista).
HASHES_DE_SEMILLA: frozenset[str] = frozenset({
    # 'agecare123' — 900_seed_dev, 935_seed_medico_demo, 947_cuentas_demo
    "$2b$12$sOwnF0GBHVfW/6AuaTTIoez598bSRvAjjd.MhockXbT6sCX1.v4Xe",
    # 932_seed_usuario_externo
    "$2b$12$PhFlUg1xEBTGKQuSYaBy.ODxdKlWAShWRiJxT0w85tC15kZaSNK/.",
})


def es_produccion() -> bool:
    return get_settings().is_production


def es_cuenta_de_demostracion(password_hash: str | None) -> bool:
    """True si la cuenta usa la clave publica de las semillas."""
    return bool(password_hash) and password_hash in HASHES_DE_SEMILLA


def bloqueada_en_produccion(password_hash: str | None) -> bool:
    """True si esta cuenta no puede operar en este entorno."""
    return es_produccion() and es_cuenta_de_demostracion(password_hash)


def error_cuenta_demo() -> ApiError:
    return ApiError(
        status_code=403,
        code="DEMO_ACCOUNT_DISABLED",
        message=(
            "Esta es una cuenta de demostración y está deshabilitada en "
            "producción. Pide al equipo de AgeCare que le asigne una clave propia."
        ),
    )


async def avisar_cuentas_demo(conn) -> int:
    """Cuenta las cuentas activas con clave de semilla y lo deja en el log."""
    total = (
        await conn.execute(
            text(
                "SELECT count(*) FROM users "
                "WHERE is_active = true AND deleted_at IS NULL "
                "AND password_hash = ANY(:hashes)"
            ),
            {"hashes": list(HASHES_DE_SEMILLA)},
        )
    ).scalar() or 0
    if total:
        print(
            f"[produccion] AVISO: {total} cuenta(s) activas con la clave publica "
            "de las semillas. Quedan bloqueadas mientras no cambien su clave. "
            "Revisa backend/sql/947_cuentas_demo.sql."
        )
    return int(total)
