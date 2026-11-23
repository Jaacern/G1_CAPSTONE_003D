"""WebSocket del chat: las mismas reglas de acceso que el HTTP. Auditoria de cierre, 2026-11.

Antes el WebSocket solo miraba que hubiera una membresia viva. Se comprueba
que ahora tambien rechaza (cierre 4003):
  - a un medico cuya habilitacion fue revocada (DOCTOR_NOT_VERIFIED en HTTP);
  - a una cuenta desactivada;
  - un patient_id que no es uuid (antes reventaba con un error de la base).
Y que el medico habilitado y el familiar siguen entrando.

Usa el TestClient de Starlette (sincrono), que es el que sabe abrir un
WebSocket. Por eso la preparacion y la limpieza van en asyncio.run aparte y
el pool de la base se suelta entre una y otra: cada bucle de eventos necesita
sus propias conexiones.
"""
import os
os.environ.setdefault("POSTGRES_HOST", "127.0.0.1")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("STORAGE_LOCAL_DIR", "/tmp/agecare-files-test")
os.environ.setdefault("STORAGE_PUBLIC_BASE_URL", "http://testserver")

import pathlib as _pl
import sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))

import asyncio  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402

from fastapi import FastAPI  # noqa: E402
from jose import jwt  # noqa: E402
from sqlalchemy import text as _t  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402
from starlette.websockets import WebSocketDisconnect  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.db import engine as _eng  # noqa: E402
from app.errors import register_error_handlers  # noqa: E402
from app.routers import chat  # noqa: E402

app = FastAPI()
register_error_handlers(app)
app.include_router(chat.router)

PACIENTE = "33333333-3333-4333-8333-333333333333"
FAMILIAR = "11111111-1111-4111-8111-111111111111"
n = ok = 0


def check(nombre, cond, detalle=""):
    global n, ok
    n += 1
    if cond:
        ok += 1
        print(f"  OK   {nombre}")
    else:
        print(f"  FALLA {nombre}  {detalle}")


def tok(uid):
    cfg = get_settings()
    return jwt.encode({"sub": uid, "type": "access",
                       "exp": int((datetime.now(timezone.utc) + timedelta(minutes=10)).timestamp())},
                      cfg.jwt_secret, algorithm=cfg.jwt_algorithm)


def intentar(client, paciente, uid):
    """Devuelve 'aceptado' o el codigo de cierre."""
    try:
        with client.websocket_connect(f"/api/v1/patients/{paciente}/chat/ws?token={tok(uid)}") as ws:
            ws.close()
            return "aceptado"
    except WebSocketDisconnect as e:
        return e.code


async def _sql(consulta, params=None, *, valor=False):
    async with _eng.begin() as c:
        r = await c.execute(_t(consulta), params or {})
        v = r.scalar() if valor else None
    await _eng.dispose()
    return v


async def _soltar_pool():
    # Las conexiones abiertas por el TestClient pertenecen a otro bucle.
    await _eng.dispose(close=False)


def main():
    doctora = asyncio.run(_sql(
        "SELECT id::text FROM users WHERE lower(email) = 'doctora@agecare.cl'", valor=True))
    if doctora is None:
        print("  (no hay cuenta doctora@agecare.cl: se omite)")
        return 0
    revocado_antes = asyncio.run(_sql(
        "SELECT revoked_at IS NOT NULL FROM doctor_profiles WHERE user_id = CAST(:u AS uuid)",
        {"u": doctora}, valor=True))
    if revocado_antes:
        print("  (la doctora ya esta revocada en esta base: se omite)")
        return 0

    try:
        with TestClient(app) as client:
            check("la doctora habilitada entra", intentar(client, PACIENTE, doctora) == "aceptado")
            check("el familiar entra", intentar(client, PACIENTE, FAMILIAR) == "aceptado")
            r = intentar(client, "no-es-un-uuid", FAMILIAR)
            check("patient_id invalido: 4003 limpio", r == 4003, str(r))
        asyncio.run(_soltar_pool())

        asyncio.run(_sql(
            "UPDATE doctor_profiles SET revoked_at = now(), revoked_reason = 'prueba ws' "
            "WHERE user_id = CAST(:u AS uuid)", {"u": doctora}))
        with TestClient(app) as client:
            r = intentar(client, PACIENTE, doctora)
            check("medico con habilitacion revocada: 4003", r == 4003, str(r))
        asyncio.run(_soltar_pool())
        asyncio.run(_sql(
            "UPDATE doctor_profiles SET revoked_at = NULL, revoked_reason = NULL "
            "WHERE user_id = CAST(:u AS uuid)", {"u": doctora}))

        asyncio.run(_sql("UPDATE users SET is_active = false WHERE id = CAST(:u AS uuid)",
                         {"u": FAMILIAR}))
        with TestClient(app) as client:
            r = intentar(client, PACIENTE, FAMILIAR)
            check("cuenta desactivada con token vigente: 4003", r == 4003, str(r))
        asyncio.run(_soltar_pool())
    finally:
        asyncio.run(_sql(
            "UPDATE doctor_profiles SET revoked_at = NULL, revoked_reason = NULL "
            "WHERE user_id = CAST(:u AS uuid) AND revoked_reason = 'prueba ws'", {"u": doctora}))
        asyncio.run(_sql("UPDATE users SET is_active = true WHERE id = CAST(:u AS uuid)",
                         {"u": FAMILIAR}))

    print(f"\nresultado: {ok} de {n}")
    return 0 if ok == n else 1


import sys  # noqa: E402

sys.exit(main())
