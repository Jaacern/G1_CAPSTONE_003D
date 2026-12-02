"""Correcciones de la auditoria de cierre (2026-11), en modo desarrollo.

  1. Cabeceras de seguridad en toda respuesta y no-store en /api/v1.
  2. IP real del cliente: solo se cree a la cabecera si la conexion viene de
     un proxy de confianza (rate limiting y registro de accesos).
  3. Refresh token: dos renovaciones simultaneas con el mismo token ya no
     dejan dos sesiones vivas; la segunda se trata como reuso.
  4. Refresh token de una cuenta desactivada: no renueva.
  5. Login: un correo inexistente tambien gasta una verificacion bcrypt
     (no se puede saber por el tiempo de respuesta si el correo existe).
"""
import os
os.environ.setdefault("POSTGRES_HOST", "127.0.0.1")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("STORAGE_LOCAL_DIR", "/tmp/agecare-files-test")
os.environ.setdefault("STORAGE_PUBLIC_BASE_URL", "http://testserver")
os.environ["AGECARE_ENV"] = "development"
# Red de confianza solo para las pruebas de ip_cliente. El cliente de httpx
# llega como 127.0.0.1, que NO esta en ella: el resto de la app no cambia.
os.environ["RATE_LIMIT_TRUSTED_PROXIES"] = "10.99.0.0/16, fd00::/8"

import pathlib as _pl
import sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))

import asyncio  # noqa: E402
import uuid  # noqa: E402

import httpx  # noqa: E402
from sqlalchemy import text as _t  # noqa: E402
from starlette.requests import Request  # noqa: E402

import app.routers.auth as auth_mod  # noqa: E402
from app.db import engine as _eng  # noqa: E402
from app.main import app  # noqa: E402
from app.ratelimit import ip_cliente, ip_para_registro, limiter  # noqa: E402
from app.security import hash_password  # noqa: E402

n = ok = 0


def check(nombre, cond, detalle=""):
    global n, ok
    n += 1
    if cond:
        ok += 1
        print(f"  OK   {nombre}")
    else:
        print(f"  FALLA {nombre}  {detalle}")


def peticion(par: str, cabeceras: dict[str, str] | None = None) -> Request:
    scope = {
        "type": "http", "method": "GET", "path": "/", "query_string": b"",
        "headers": [(k.lower().encode(), v.encode()) for k, v in (cabeceras or {}).items()],
        "client": (par, 5555),
    }
    return Request(scope)


def probar_ip_cliente():
    print("-- IP real del cliente")
    check("sin proxy: la IP de la conexion",
          ip_cliente(peticion("203.0.113.9")) == "203.0.113.9")
    check("cabecera desde un origen NO confiable: se ignora",
          ip_cliente(peticion("203.0.113.9", {"CF-Connecting-IP": "1.2.3.4"})) == "203.0.113.9")
    check("X-Forwarded-For desde un origen NO confiable: se ignora",
          ip_cliente(peticion("203.0.113.9", {"X-Forwarded-For": "1.2.3.4"})) == "203.0.113.9")
    check("desde el proxy de confianza: CF-Connecting-IP",
          ip_cliente(peticion("10.99.0.5", {"CF-Connecting-IP": "198.51.100.20"})) == "198.51.100.20")
    check("desde el proxy, sin CF: ultimo salto de X-Forwarded-For",
          ip_cliente(peticion("10.99.0.5", {"X-Forwarded-For": "1.1.1.1, 198.51.100.21"}))
          == "198.51.100.21")
    check("desde el proxy, cabecera basura: la IP de la conexion",
          ip_cliente(peticion("10.99.0.5", {"CF-Connecting-IP": "<script>"})) == "10.99.0.5")
    check("IPv6 de confianza tambien",
          ip_cliente(peticion("fd00::1", {"CF-Connecting-IP": "2001:db8::7"})) == "2001:db8::7")
    check("para el registro (inet), sin cliente: None",
          ip_para_registro(Request({"type": "http", "method": "GET", "path": "/",
                                    "query_string": b"", "headers": []})) is None)


async def run():
    probar_ip_cliente()
    limiter.enabled = False  # los limites tienen sus propias pruebas

    uid = str(uuid.uuid4())
    correo = f"cierre-{uid[:8]}@agecare.cl"
    async with _eng.begin() as c:
        await c.execute(_t(
            "INSERT INTO users (id, email, password_hash, first_name, last_name, locale) "
            "VALUES (CAST(:id AS uuid), :e, :h, 'Prueba', 'Cierre', 'es')"),
            {"id": uid, "e": correo, "h": hash_password("ClaveCierre2026")})

    try:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://t") as client:
            print("-- Cabeceras de seguridad")
            r = await client.post("/api/v1/auth/login",
                                  json={"email": correo, "password": "ClaveCierre2026"})
            check("login de la cuenta de prueba", r.status_code == 200, r.text[:160])
            check("nosniff", r.headers.get("x-content-type-options") == "nosniff")
            check("X-Frame-Options DENY", r.headers.get("x-frame-options") == "DENY")
            check("Referrer-Policy no-referrer", r.headers.get("referrer-policy") == "no-referrer")
            check("no-store en /api/v1", r.headers.get("cache-control") == "no-store",
                  str(r.headers.get("cache-control")))
            r2 = await client.get("/health")
            check("las cabeceras tambien fuera de /api/v1",
                  r2.headers.get("x-frame-options") == "DENY")
            check("fuera de /api/v1 no se fuerza no-store",
                  r2.headers.get("cache-control") != "no-store")
            r3 = await client.get("/docs")
            check("en desarrollo /docs sigue publicado", r3.status_code == 200, str(r3.status_code))

            refresh = r.json()["refresh_token"]

            print("-- Refresh simultaneo con el mismo token")
            a, b = await asyncio.gather(
                client.post("/api/v1/auth/refresh", json={"refresh_token": refresh}),
                client.post("/api/v1/auth/refresh", json={"refresh_token": refresh}),
            )
            codigos = sorted([a.status_code, b.status_code])
            check("solo una de las dos renueva", codigos == [200, 401], str(codigos))
            ganador = a if a.status_code == 200 else b
            if ganador.status_code == 200:
                nuevo = ganador.json()["refresh_token"]
                r = await client.post("/api/v1/auth/refresh", json={"refresh_token": nuevo})
                check("y la familia quedo anulada por reuso (el nuevo tampoco sirve)",
                      r.status_code == 401, r.text[:120])
            async with _eng.connect() as c:
                vivos = (await c.execute(_t(
                    "SELECT count(*) FROM refresh_tokens "
                    "WHERE user_id = CAST(:id AS uuid) AND revoked_at IS NULL"), {"id": uid})).scalar()
            check("no queda ninguna sesion viva de esa familia", vivos == 0, str(vivos))

            print("-- Refresh de una cuenta desactivada")
            r = await client.post("/api/v1/auth/login",
                                  json={"email": correo, "password": "ClaveCierre2026"})
            refresh = r.json()["refresh_token"]
            async with _eng.begin() as c:
                await c.execute(_t("UPDATE users SET is_active = false WHERE id = CAST(:id AS uuid)"),
                                {"id": uid})
            r = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
            check("no renueva: 401", r.status_code == 401, r.text[:120])
            async with _eng.begin() as c:
                await c.execute(_t("UPDATE users SET is_active = true WHERE id = CAST(:id AS uuid)"),
                                {"id": uid})

            print("-- Login sin enumeracion por tiempo")
            llamadas = []
            original = auth_mod.verify_password

            def espia(clave, h):
                llamadas.append(h)
                return original(clave, h)

            auth_mod.verify_password = espia
            try:
                r = await client.post("/api/v1/auth/login",
                                      json={"email": f"no-existe-{uid[:6]}@agecare.cl",
                                            "password": "Cualquiera123"})
            finally:
                auth_mod.verify_password = original
            check("correo inexistente: 401 con el mismo mensaje",
                  r.status_code == 401 and "incorrectos" in r.text, r.text[:120])
            check("y aun asi se verifico un hash bcrypt", len(llamadas) == 1, str(len(llamadas)))
    finally:
        async with _eng.begin() as c:
            await c.execute(_t("DELETE FROM refresh_tokens WHERE user_id = CAST(:id AS uuid)"), {"id": uid})
            await c.execute(_t("DELETE FROM users WHERE id = CAST(:id AS uuid)"), {"id": uid})
        await _eng.dispose()

    print(f"\nresultado: {ok} de {n}")
    return 0 if ok == n else 1


import sys  # noqa: E402

sys.exit(asyncio.run(run()))
