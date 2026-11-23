"""Controles de produccion (AGECARE_ENV=production). Auditoria de cierre, 2026-11.

Lo que se comprueba:
  - Una cuenta con la clave publica de las semillas no inicia sesion, y una
    sesion que ya tenia (token emitido antes) deja de servir.
  - Tampoco renueva la sesion con su refresh token.
  - En cuanto la cuenta cambia su clave, vuelve a funcionar.
  - /docs, /openapi.json y /test no se publican en produccion.
  - La lista HASHES_DE_SEMILLA cubre todos los hashes que hay en backend/sql:
    si alguien agrega una semilla con otra clave, esta prueba lo avisa.

Usa una cuenta temporal propia (no toca las cuentas demo que usan las demas
pruebas) y la borra al terminar.
"""
import os
os.environ.setdefault("POSTGRES_HOST", "127.0.0.1")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("STORAGE_LOCAL_DIR", "/tmp/agecare-files-test")
os.environ.setdefault("STORAGE_PUBLIC_BASE_URL", "http://testserver")
# A proposito sin setdefault: esta prueba es sobre el modo produccion.
os.environ["AGECARE_ENV"] = "production"
os.environ.pop("AGECARE_EXPOSE_DOCS", None)

import pathlib as _pl
import sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))

import asyncio  # noqa: E402
import re  # noqa: E402
import uuid  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402

import httpx  # noqa: E402
from jose import jwt  # noqa: E402
from sqlalchemy import text as _t  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.db import engine as _eng  # noqa: E402
from app.main import app  # noqa: E402
from app.produccion import HASHES_DE_SEMILLA  # noqa: E402
from app.ratelimit import limiter  # noqa: E402
from app.security import hash_password  # noqa: E402

HASH_DEMO = "$2b$12$sOwnF0GBHVfW/6AuaTTIoez598bSRvAjjd.MhockXbT6sCX1.v4Xe"  # agecare123
UID = str(uuid.uuid4())
CORREO = f"demo-prod-{UID[:8]}@agecare.cl"

n = ok = 0


def check(nombre, cond, detalle=""):
    global n, ok
    n += 1
    if cond:
        ok += 1
        print(f"  OK   {nombre}")
    else:
        print(f"  FALLA {nombre}  {detalle}")


def token(uid):
    cfg = get_settings()
    t = jwt.encode({"sub": uid, "type": "access",
                    "exp": int((datetime.now(timezone.utc) + timedelta(minutes=10)).timestamp())},
                   cfg.jwt_secret, algorithm=cfg.jwt_algorithm)
    return {"Authorization": f"Bearer {t}"}


def codigo(r):
    try:
        return r.json().get("error", {}).get("code")
    except Exception:  # noqa: BLE001
        return None


async def run():
    check("el entorno de la prueba es produccion", get_settings().is_production)

    # Todos los hashes de las semillas estan en la lista.
    sql = _pl.Path(__file__).resolve().parents[2] / "sql"
    en_sql = set()
    for p in sql.glob("*.sql"):
        en_sql |= set(re.findall(r"\$2[aby]\$\d\d\$[./A-Za-z0-9]{53}", p.read_text(encoding="utf-8")))
    faltan = en_sql - HASHES_DE_SEMILLA
    check("HASHES_DE_SEMILLA cubre todos los hashes de backend/sql",
          not faltan, f"faltan: {sorted(faltan)}")

    limiter.enabled = False  # los limites por IP tienen su propia prueba

    async with _eng.begin() as c:
        await c.execute(_t(
            "INSERT INTO users (id, email, password_hash, first_name, last_name, locale) "
            "VALUES (CAST(:id AS uuid), :e, :h, 'Demo', 'Produccion', 'es')"),
            {"id": UID, "e": CORREO, "h": HASH_DEMO})
        # Un refresh token emitido "antes" de activar produccion.
        rt_claro = "r" * 64
        import hashlib
        await c.execute(_t(
            "INSERT INTO refresh_tokens (user_id, token_hash, family_id, expires_at) "
            "VALUES (CAST(:id AS uuid), :th, gen_random_uuid(), now() + interval '1 day')"),
            {"id": UID, "th": hashlib.sha256(rt_claro.encode()).hexdigest()})

    try:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://t") as client:
            r = await client.post("/api/v1/auth/login",
                                  json={"email": CORREO, "password": "agecare123"})
            check("login con la clave publica: 403", r.status_code == 403, r.text[:160])
            check("con codigo DEMO_ACCOUNT_DISABLED",
                  codigo(r) == "DEMO_ACCOUNT_DISABLED", r.text[:160])
            check("y sin tokens en la respuesta", "access_token" not in r.text)

            r = await client.post("/api/v1/auth/login",
                                  json={"email": CORREO, "password": "otra-clave-1"})
            check("clave equivocada sigue siendo 401 (no revela que es demo)",
                  r.status_code == 401, r.text[:160])

            r = await client.get("/api/v1/users/me", headers=token(UID))
            check("una sesion ya emitida deja de servir: 403",
                  r.status_code == 403 and codigo(r) == "DEMO_ACCOUNT_DISABLED", r.text[:160])

            r = await client.post("/api/v1/auth/refresh", json={"refresh_token": rt_claro})
            check("tampoco renueva con su refresh token",
                  r.status_code in (401, 403) and "access_token" not in r.text, r.text[:160])

            r = await client.post("/api/v1/auth/password/recovery", json={"email": CORREO})
            check("recuperar clave responde 202 como siempre", r.status_code == 202, r.text[:120])
            async with _eng.connect() as c:
                codigos = (await c.execute(_t(
                    "SELECT count(*) FROM password_reset_tokens WHERE user_id = CAST(:id AS uuid)"),
                    {"id": UID})).scalar()
            check("pero a una cuenta demo no se le genera codigo", codigos == 0, str(codigos))

            # El personal le cambia la clave (en la base): vuelve a operar.
            async with _eng.begin() as c:
                await c.execute(_t("UPDATE users SET password_hash = :h WHERE id = CAST(:id AS uuid)"),
                                {"h": hash_password("ClaveNueva2026"), "id": UID})
            r = await client.post("/api/v1/auth/login",
                                  json={"email": CORREO, "password": "ClaveNueva2026"})
            check("con clave propia vuelve a iniciar sesion", r.status_code == 200, r.text[:160])
            r = await client.get("/api/v1/users/me", headers=token(UID))
            check("y su sesion funciona", r.status_code == 200, r.text[:160])

            # Herramientas de desarrollo ocultas.
            r = await client.get("/docs")
            check("/docs no se publica en produccion", r.status_code == 404, str(r.status_code))
            r = await client.get("/openapi.json")
            check("/openapi.json tampoco", r.status_code == 404, str(r.status_code))
            r = await client.get("/test")
            check("ni el cliente /test", r.status_code == 404, str(r.status_code))
            r = await client.get("/")
            check("la raiz no anuncia /docs", "docs" not in r.text, r.text[:120])
            r = await client.get("/health")
            check("/health sigue respondiendo", r.status_code == 200, r.text[:80])
    finally:
        async with _eng.begin() as c:
            await c.execute(_t("DELETE FROM refresh_tokens WHERE user_id = CAST(:id AS uuid)"), {"id": UID})
            await c.execute(_t("DELETE FROM password_reset_tokens WHERE user_id = CAST(:id AS uuid)"), {"id": UID})
            await c.execute(_t("DELETE FROM users WHERE id = CAST(:id AS uuid)"), {"id": UID})
        await _eng.dispose()

    print(f"\nresultado: {ok} de {n}")
    return 0 if ok == n else 1


import sys  # noqa: E402

sys.exit(asyncio.run(run()))
