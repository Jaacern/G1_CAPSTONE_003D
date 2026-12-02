"""Punto de entrada de la API AgeCare (FastAPI)."""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from slowapi.errors import RateLimitExceeded

from app.acceso import middleware_de_accesos
from app.errors import register_error_handlers
from app.ratelimit import limiter
from app.routers import (
    admin,
    admin_users,
    alerts,
    assistant,
    auth,
    caregiver,
    caregiver_profile,
    chat,
    checkins,
    content,
    devices,
    documents,
    files,
    gallery,
    health,
    logbook,
    marketplace,
    medications,
    music,
    patients,
    _prn,
    reports,
    speech,
    tasks,
    timeline,
    treatments,
    vitals,
)

# Directorio de archivos estáticos del test client.
# Está dentro de app/static/ → se copia al contenedor con el COPY de la imagen.
# Se puede sobreescribir con AGECARE_FRONT_DIR para apuntar a otro lugar.
_FRONT_DIR = os.environ.get(
    "AGECARE_FRONT_DIR",
    os.path.join(os.path.dirname(__file__), "static")
)


def _custom_swagger_html() -> str:
    """Swagger UI estándar de FastAPI con un botón TEST en el header."""
    return """<!DOCTYPE html>
<html>
<head>
  <title>AgeCare API – Docs</title>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="stylesheet" type="text/css"
        href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css" >
  <style>
    body { margin: 0; background: #fafafa; }
    /* ── Test banner ── */
    #test-banner {
      background: linear-gradient(135deg, #3b6fd4, #2455b3);
      color: #fff;
      padding: 10px 20px;
      display: flex;
      align-items: center;
      gap: 16px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 13px;
    }
    #test-banner a {
      color: #fff;
      text-decoration: none;
      font-weight: 700;
      padding: 6px 16px;
      border: 2px solid rgba(255,255,255,0.7);
      border-radius: 8px;
      transition: background .15s;
    }
    #test-banner a:hover { background: rgba(255,255,255,0.2); }
    #test-banner .spacer { flex: 1; }
    #test-banner .pill {
      background: rgba(255,255,255,0.15);
      padding: 3px 10px;
      border-radius: 20px;
      font-size: 11px;
    }
  </style>
</head>
<body>
<div id="test-banner">
  <span>🩺 <strong>AgeCare API</strong></span>
  <span class="pill">v0.1.0</span>
  <span class="spacer"></span>
  <a href="/test" target="_blank">🧪 TEST — Abrir cliente de prueba</a>
</div>
<div id="swagger-ui"></div>
<script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"> </script>
<script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-standalone-preset.js"> </script>
<script>
window.onload = function() {
  SwaggerUIBundle({
    url: "/openapi.json",
    dom_id: '#swagger-ui',
    presets: [SwaggerUIBundle.presets.apis, SwaggerUIStandalonePreset],
    layout: "StandaloneLayout",
    deepLinking: true,
    persistAuthorization: true,
  })
}
</script>
</body>
</html>"""


from app.config import get_settings as _get_settings  # noqa: E402

_cfg = _get_settings()

app = FastAPI(
    # En produccion /openapi.json no se publica salvo AGECARE_EXPOSE_DOCS=true:
    # es el mapa completo de la API para quien la quiera atacar.
    openapi_url="/openapi.json" if _cfg.expose_docs else None,
    title="AgeCare API",
    version="0.1.0",
    description=(
        "API del backend AgeCare. Módulos implementados sobre las tablas SQL "
        "existentes: 3 (auth), 4 (pacientes/onboarding), 5 (vitals/semáforo), "
        "6 (medicamentos/adherencia), 9 (alertas/SOS)."
    ),
    # Desactivamos los docs automáticos para usar nuestra versión customizada.
    docs_url=None,
    redoc_url=None,
)

# CORS: permite que un HTML/frontend en otro origen (otra máquina o puerto)
# llame a la API desde el navegador. '*' por defecto (desarrollo); en
# producción CORS_ALLOW_ORIGINS lleva los dominios reales del frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cfg.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registro de accesos al expediente (RNF-14): quién consultó qué parte del
# expediente de qué paciente y cuándo. Va como middleware para que cubra todas
# las lecturas de paciente sin depender de que cada endpoint se acuerde.
app.middleware("http")(middleware_de_accesos)


# Cabeceras de seguridad en todas las respuestas (auditoria de cierre,
# 2026-11). No habia ninguna. Se eligieron las que no pueden romper nada:
#   - nosniff: el navegador no reinterpreta un archivo subido como HTML.
#   - X-Frame-Options DENY: nadie embebe la app o el panel en un iframe
#     ajeno para engañar al usuario (clickjacking).
#   - Referrer-Policy no-referrer: los enlaces firmados (?t=, /uploads/...)
#     no viajan en la cabecera Referer a otros sitios.
#   - no-store en /api/v1: son datos de salud; ni el navegador ni un proxy
#     intermedio deben guardar copia. Si el endpoint ya fijo su propia
#     politica (los archivos usan private, max-age=300) se respeta.
# No se agrega CSP a proposito: Flutter Web necesita evaluar codigo y una CSP
# mal ajustada deja la app en blanco. HSTS lo pone Cloudflare en el borde.
@app.middleware("http")
async def _cabeceras_de_seguridad(request, call_next):
    response = await call_next(request)
    h = response.headers
    h.setdefault("X-Content-Type-Options", "nosniff")
    h.setdefault("X-Frame-Options", "DENY")
    h.setdefault("Referrer-Policy", "no-referrer")
    if request.url.path.startswith("/api/v1"):
        h.setdefault("Cache-Control", "no-store")
    return response

# Rate limiting por IP (DevSecOps — hallazgos F3/F4 de la auditoria). El
# limiter se adjunta al estado de la app y los endpoints sensibles lo aplican
# con @limiter.limit(...). Su excepcion se traduce al formato de error estandar
# (code=RATE_LIMITED, 429) para que el cliente la maneje igual que el resto.
app.state.limiter = limiter


@app.on_event("startup")
async def _verificar_configuracion_segura() -> None:
    """Puerta de seguridad al arrancar (DevSecOps — F5).

    Rechaza el arranque si el secreto JWT es el default inseguro del repo o es
    demasiado corto. Igual que la migracion en entrypoint.sh: es preferible que
    el servicio NO parta a que parta firmando tokens con un secreto publico.
    """
    from app.config import ensure_secure_jwt_secret

    ensure_secure_jwt_secret()

    # En produccion, avisar si quedaron cuentas con la clave publica de las
    # semillas. No detiene el arranque: produccion.py ya les niega el acceso.
    if _cfg.is_production:
        try:
            from app.db import engine
            from app.produccion import avisar_cuentas_demo

            async with engine.connect() as conn:
                await avisar_cuentas_demo(conn)
        except Exception as e:  # noqa: BLE001
            print(f"[produccion] no se pudo revisar las cuentas demo: {e}")


@app.exception_handler(RateLimitExceeded)
async def _rate_limit_handler(request, exc):
    from app.errors import _error_body

    return JSONResponse(
        status_code=429,
        content=_error_body(
            "RATE_LIMITED",
            "Demasiadas solicitudes. Intenta de nuevo en unos segundos.",
            request,
        ),
    )


register_error_handlers(app)

# Endpoints operacionales (fuera de /api/v1).
app.include_router(health.router)

# Módulos de negocio (todos cuelgan de /api/v1).
app.include_router(auth.router)
# Administracion del catalogo comercial. Va aparte del resto porque su
# permiso no es una membresia en un paciente sino ser personal de la empresa.
app.include_router(admin.router)
app.include_router(admin_users.router)
app.include_router(patients.router)
app.include_router(vitals.router)
app.include_router(medications.router)
app.include_router(treatments.router)
app.include_router(_prn.router)
app.include_router(reports.router)
app.include_router(alerts.router)
app.include_router(files.router)
app.include_router(logbook.router)
# Historial unificado del paciente (bitácora, dosis, alertas, vitales...).
app.include_router(timeline.router)
app.include_router(tasks.router)
app.include_router(documents.router)
app.include_router(caregiver.router)
app.include_router(caregiver_profile.router)
app.include_router(marketplace.router)
app.include_router(marketplace.jobs_router)
app.include_router(gallery.router)
app.include_router(chat.router)
app.include_router(music.router)
app.include_router(assistant.router)
app.include_router(content.router)
# Check-in diario del adulto mayor (RF-38).
app.include_router(checkins.router)
app.include_router(speech.router)
app.include_router(devices.router)


@app.get("/", tags=["root"])
async def root():
    if not _cfg.expose_docs:
        return {"service": "agecare-api"}
    return {"service": "agecare-api", "docs": "/docs", "test": "/test"}


# ── Swagger UI personalizado con botón TEST ──────────────────────
# /docs y el cliente /test son herramientas de desarrollo. En produccion no
# se registran (salvo AGECARE_EXPOSE_DOCS=true): una ruta que no existe
# responde 404 sin revelar nada.
if _cfg.expose_docs:
    @app.get("/docs", include_in_schema=False)
    async def custom_swagger_ui():
        return HTMLResponse(_custom_swagger_html())


# ── Panel de administracion (personal de Alloxentric) ──
# Es la app Flutter Web de admin_web/, compilada con --base-href /admin/ y
# copiada a static/admin_web. Se sirve desde la misma API para que no pueda
# quedar apuntando a otra version de ella.
_ADMIN_DIR = os.environ.get(
    "AGECARE_ADMIN_DIR", os.path.join(_FRONT_DIR, "admin_web")
)

if os.path.isfile(os.path.join(_ADMIN_DIR, "index.html")):
    app.mount(
        "/admin",
        StaticFiles(directory=_ADMIN_DIR, html=True),
        name="admin_web",
    )
else:
    @app.get("/admin", include_in_schema=False)
    async def admin_web_no_compilado():
        return HTMLResponse(
            "<h1>Panel de administracion no compilado</h1>"
            "<p>Compila admin_web con <code>flutter build web --base-href /admin/</code> "
            "y copia build/web a app/static/admin_web.</p>",
            status_code=404,
        )


# ── App principal en el navegador (familiar, cuidadora, medico, adulto mayor) ──
# Es la app Flutter de frontend/, compilada para web con --base-href /app/ y
# copiada a static/app_web. Va en el mismo origen que la API: asi el navegador
# no hace peticiones entre dominios y una presentacion se hace abriendo un link.
_APP_WEB_DIR = os.environ.get(
    "AGECARE_APP_WEB_DIR", os.path.join(_FRONT_DIR, "app_web")
)

if os.path.isfile(os.path.join(_APP_WEB_DIR, "index.html")):
    app.mount(
        "/app",
        StaticFiles(directory=_APP_WEB_DIR, html=True),
        name="app_web",
    )
else:
    @app.get("/app", include_in_schema=False)
    async def app_web_no_compilada():
        return HTMLResponse(
            "<h1>App web no compilada</h1>"
            "<p>Compila frontend con <code>flutter build web --base-href /app/</code> "
            "y copia build/web a app/static/app_web.</p>",
            status_code=404,
        )


# ── Cliente de prueba: sirve el HTML y los assets desde /front ───
if _cfg.expose_docs:
    @app.get("/test", include_in_schema=False)
    async def test_client():
        """Sirve el cliente de prueba HTML (test.html) desde la carpeta front/."""
        path = os.path.join(_FRONT_DIR, "test.html")
        if os.path.exists(path):
            return FileResponse(path, media_type="text/html")
        return HTMLResponse("<h1>test.html no encontrado</h1><p>Asegúrate de que front/test.html existe.</p>", status_code=404)


    @app.get("/test/Wireframe_Familiar_v1.html", include_in_schema=False)
    async def wireframe_familiar():
        path = os.path.join(_FRONT_DIR, "Wireframe_Familiar_v1.html")
        return FileResponse(path, media_type="text/html") if os.path.exists(path) else HTMLResponse("Not found", 404)


    @app.get("/test/Wireframe_Suite_v1.html", include_in_schema=False)
    async def wireframe_suite():
        path = os.path.join(_FRONT_DIR, "Wireframe_Suite_v1.html")
        return FileResponse(path, media_type="text/html") if os.path.exists(path) else HTMLResponse("Not found", 404)


    @app.get("/test/{filename:path}", include_in_schema=False)
    async def test_static(filename: str):
        """Sirve assets estáticos del directorio front/ (imágenes, etc.)."""
        # Protección básica: bloquea path traversal
        safe = os.path.normpath(filename).lstrip("/")
        if ".." in safe:
            return HTMLResponse("Forbidden", status_code=403)
        path = os.path.join(_FRONT_DIR, safe)
        if os.path.exists(path) and os.path.isfile(path):
            return FileResponse(path)
        return HTMLResponse("Not found", status_code=404)
