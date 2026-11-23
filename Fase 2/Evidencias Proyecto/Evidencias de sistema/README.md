<div align="center">

<img src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRBUB5NxN49OL9L-_ZM5faV-gPJEJonlr7K1WY057Dq&s=10" alt="Alloxtentric Logo" width="160"/>
<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/a/aa/Logo_DuocUC.svg/3840px-Logo_DuocUC.svg.png" alt="Duoc UC Logo" width="220"/>

# 🩺 AgeCare

### Plataforma Digital Integral de Cuidado de Adultos Mayores

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Flutter](https://img.shields.io/badge/Mobile-Flutter-02569B?style=for-the-badge&logo=flutter)](https://flutter.dev/)
[![PostgreSQL](https://img.shields.io/badge/DB-PostgreSQL-336791?style=for-the-badge&logo=postgresql)](https://www.postgresql.org/)
[![Azure](https://img.shields.io/badge/Cloud-Microsoft_Azure-0078D4?style=for-the-badge&logo=microsoftazure)](https://azure.microsoft.com/)
[![Docker](https://img.shields.io/badge/Infra-Docker-2496ED?style=for-the-badge&logo=docker)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-Academic-blueviolet?style=for-the-badge)](./LICENSE)

**Capstone APT122 · PTY4614 · Grupo 1 · Sección 003D**
**Ingeniería en Informática — Sede San Andrés · Duoc UC**

<sub>¿Quieres entender el contexto académico detrás de este proyecto? → [Visita nuestra Wiki](https://github.com/Jaacern/G1_CAPSTONE_003D/wiki)</sub>

</div>

---

> 📍 **Ubicación:** esta carpeta (`Fase 2/Evidencias Proyecto/Evidencias de sistema/`) contiene el **código fuente fullstack**
> de AgeCare (backend, frontend y app de reloj). La documentación académica del proyecto
> (ERS, UML, modelo de datos, autoevaluaciones y evidencias) vive en las carpetas
> `Fase 1/` y `Fase 2/` de este mismo repositorio.

---

## 📋 Tabla de Contenidos

1. [🔍 Contexto y Problemática](#-contexto-y-problemática)
2. [💡 Descripción del Proyecto](#-descripción-del-proyecto)
3. [🎯 Objetivos](#-objetivos)
4. [👥 Equipo](#-equipo)
5. [🏗️ Arquitectura del Sistema](#️-arquitectura-del-sistema)
6. [🛠️ Stack Tecnológico](#️-stack-tecnológico)
7. [📐 Metodología](#-metodología)
8. [📅 Carta Gantt](#-carta-gantt)
9. [📦 Fases del Proyecto](#-fases-del-proyecto)
10. [📂 Estructura del Código](#-estructura-del-código)
11. [⚙️ Instalación y Ejecución](#️-instalación-y-ejecución)
12. [🔐 Seguridad](#-seguridad)
13. [🧭 Limitaciones conocidas y trabajo futuro](#-limitaciones-conocidas-y-trabajo-futuro)
14. [📖 Documentación Adicional](#-documentación-adicional)

---

## 🔍 Contexto y Problemática

### El problema

Chile enfrenta un acelerado proceso de envejecimiento poblacional. Según proyecciones del INE, para 2050 más del **22% de la población será mayor de 65 años**. Este fenómeno genera una presión creciente sobre los sistemas de salud, las familias y los cuidadores formales e informales.

Hoy en día, el cuidado de adultos mayores se caracteriza por:

| 🔴 Problema | 🟢 Impacto |
|------------|-----------|
| 🔴 Fragmentación de información clínica | 🟢 Retrasos en respuesta ante emergencias |
| 🔴 Falta de coordinación entre familia y cuidadores | 🟢 Errores en medicación y seguimiento |
| 🔴 Ausencia de monitoreo continuo a distancia | 🟢 Incidentes no detectados a tiempo |
| 🔴 Interfaces tecnológicas poco accesibles para adultos mayores | 🟢 Baja adopción de herramientas digitales |
| 🔴 Inexistencia de un canal unificado de comunicación | 🟢 Información dispersa en llamadas, mensajes y papeles |

### Relevancia sociosanitaria

La descoordinación en el ecosistema de cuidado retarda la toma de decisiones críticas y aumenta el riesgo de complicaciones de salud evitables. **AgeCare** aborda esta brecha mediante una plataforma HealthTech que centraliza monitoreo, alertas, coordinación clínica y asistencia con inteligencia artificial en un único ecosistema digital multi-rol.

---

## 💡 Descripción del Proyecto

**AgeCare** es una plataforma digital integral de cuidado de adultos mayores, compuesta por:

- 📱 **Aplicaciones móviles** para Familias, Cuidadores, Médicos y el propio Adulto Mayor
- ⌚ **App de reloj (Wear OS)** para captura de signos vitales (pulso) en tiempo real
- 🖥️ **Panel web administrativo** para gestión clínica centralizada
- 🤖 **Asistente IA generativa** para soporte clínico contextualizado
- 📡 **Telemetría de signos vitales** en tiempo real desde wearables
- 🔔 **Sistema de alertas críticas** automatizadas y escaladas
- 🧾 **OCR de recetas médicas** para digitalización y adherencia farmacológica
- 🎵 **Módulo "Director Musical"** — interfaz cognitiva accesible para adultos mayores

### Roles de usuario

```
┌──────────────────────────────────────────────────────────────────────┐
│                          AgeCare Platform                              │
├──────────────┬──────────────────┬────────────────────┬──────────────┤
│ 👴 Adulto    │ 👩‍⚕️ Cuidador/a    │ 👨‍👩‍👧 Familiar       │ 🩺 Médico     │
│   Mayor      │                  │                    │              │
│ • Dictado voz│ • Historial      │ • Monitoreo remoto │ • Historial  │
│ • Recordato- │   clínico        │ • Alertas críticas │   clínico    │
│   rios       │ • Gestión meds   │ • Dashboard        │ • Recetas    │
│ • Dir.Musical│ • Reportes       │ • Comunicación     │ • Evolución  │
│ • Alertas    │ • Alertas        │ • OCR recetas      │ • Indicadores│
└──────────────┴──────────────────┴────────────────────┴──────────────┘
```

---

## 🎯 Objetivos

### Objetivo General

> Desarrollar y desplegar la plataforma **AgeCare** para centralizar el monitoreo de salud, alertas y coordinación clínica entre familiares, cuidadores, médicos y el adulto mayor, garantizando seguridad de datos y optimizando tiempos de reacción ante eventos críticos de salud.

### Objetivos Específicos

| # | Objetivo | Métrica de Éxito |
|---|----------|-----------------|
| 1 | ⚡ Reducir el tiempo de respuesta ante emergencias médicas | **-40%** en los primeros 3 meses (notificaciones push alta criticidad) |
| 2 | 💊 Aumentar adherencia farmacológica mediante recordatorios y OCR | **+35%** en el primer semestre |
| 3 | 👴 Lograr adopción diaria activa del adulto mayor | **80%** al segundo mes (interfaz accesible + dictado de voz) |
| 4 | 🚀 Garantizar rendimiento y disponibilidad de la plataforma | Latencia **<500ms (p95)** · Uptime **99.9%** en Azure |

---

## 👥 Equipo

<div align="center">

| 👤 Integrante | 🛠️ Rol en el Proyecto | 💼 Perfil Técnico |
|--------------|----------------------|------------------|
| **Javier Cerna** | Tech Lead · Full Stack · IA · DevSecOps | Backend avanzado, hardware embebido, LLMs locales, CI/CD |
| **Benjamín Camus** | Arquitecto de Datos · Data Engineering · Azure | DBA, modelado de datos, arquitectura de datos PostgreSQL, optimización Cloud |
| **Juan Mora** | DBA · Modelado Relacional | Administración de bases de datos, diseño ER, normalización |

</div>

**Carrera:** Ingeniería en Informática · **Sede:** San Andrés <br>
**Asignatura:** PTY4614 Capstone · **Código:** APT122

---

## 🏗️ Arquitectura del Sistema

Arquitectura **implementada** (despliegue actual):

```
 📱 App Flutter (web y Android)          ⌚ Reloj Wear OS (Kotlin)
    familiar · cuidadora · médico           pulso, SpO₂, caídas
    adulto mayor                            (HTTP directo, token de dispositivo)
 🖥️ Panel admin (Flutter Web)                       │
        │ HTTPS                                      │ HTTPS
        └──────────────┬─────────────────────────────┘
                       ▼
              Cloudflare Tunnel  (única entrada pública)
                       │
┌──────────────────────▼──────── VM Microsoft Azure (Ubuntu, docker compose) ─┐
│                                                                              │
│   ┌──────────────────────────────────────┐     Proveedores intercambiables   │
│   │ FastAPI (monolito modular, Python)   │───► IA: NVIDIA Nemotron (API      │
│   │  · REST + WebSocket de chat          │     compatible OpenAI) | Azure    │
│   │  · sirve /app y /admin (Flutter Web) │───► OCR: Tesseract | NVIDIA Parse │
│   │  · migraciones al arrancar           │───► Push: FCM · Correo: SMTP      │
│   └───────────────┬──────────────────────┘───► Archivos: disco local | Blob  │
│                   │                                                          │
│   mantenimiento (cada hora) · avisos (cada 30 s)  ← mismos módulos, otro     │
│                   │                                 contenedor               │
│                   ▼                                                          │
│   ┌──────────────────────────────────────┐                                   │
│   │ PostgreSQL 16 (única base)           │                                   │
│   │  datos clínicos + telemetría         │                                   │
│   │  (vital_readings particionada)       │                                   │
│   └──────────────────────────────────────┘                                   │
└──────────────────────────────────────────────────────────────────────────────┘
   🔐 HTTPS en tránsito · JWT con refresh rotatorio · autorización por
      membresía en cada consulta · rate limiting · registro de accesos (RNF-14)
```

> **Diseño objetivo vs. implementado.** La propuesta inicial contemplaba Azure
> Container Apps y una base NoSQL para la telemetría. Para la entrega se optó
> por una sola base PostgreSQL (la telemetría vive en una tabla particionada por
> tiempo) y una VM con docker compose, que es lo que se pudo operar y probar con
> el equipo y el plazo disponibles. Ambos puntos quedan como trabajo futuro;
> ver [Limitaciones conocidas y trabajo futuro](#-limitaciones-conocidas-y-trabajo-futuro).

### Capas del sistema

| Capa | Tecnología | Descripción |
|------|-----------|-------------|
| 📱 Presentación | Flutter (Dart) | App multi-rol (Android y web) + panel de administración web |
| ⌚ Captura | Kotlin (Wear OS) | App de reloj: pulso, SpO₂ y detección de caídas por acelerómetro |
| ⚙️ Lógica de Negocio | FastAPI (Python) | Monolito modular: API REST, WebSocket de chat, tareas programadas |
| 🤖 Inteligencia Artificial | NVIDIA Nemotron (API compatible con OpenAI) | Asistente sobre el expediente con guardas clínicas; proveedor intercambiable (Azure OpenAI también soportado) |
| 📄 OCR | Tesseract / NVIDIA Nemotron Parse | Lectura de recetas y documentos; Tesseract corre dentro del servidor, Nemotron Parse recibe la imagen ya saneada |
| 🗄️ Persistencia | PostgreSQL 16 | Datos clínicos, transaccionales y telemetría en una sola base |
| ☁️ Infraestructura | Microsoft Azure (VM) | Docker compose en una VM; entrada por Cloudflare Tunnel |
| 🔐 Seguridad | HTTPS + JWT | Cifrado en tránsito, autorización por recurso, DevSecOps |

---

## 🛠️ Stack Tecnológico

<div align="center">

### Backend
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![JWT](https://img.shields.io/badge/JWT-000000?style=flat-square&logo=jsonwebtokens&logoColor=white)

### Frontend / Mobile
![Flutter](https://img.shields.io/badge/Flutter-02569B?style=flat-square&logo=flutter&logoColor=white)
![Dart](https://img.shields.io/badge/Dart-0175C2?style=flat-square&logo=dart&logoColor=white)
![Kotlin](https://img.shields.io/badge/Kotlin-7F52FF?style=flat-square&logo=kotlin&logoColor=white)

### Base de Datos
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=flat-square&logo=postgresql&logoColor=white)

### Cloud e Infraestructura
![Azure](https://img.shields.io/badge/Microsoft_Azure-0078D4?style=flat-square&logo=microsoftazure&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

### IA y ML
![OpenAI](https://img.shields.io/badge/Azure_OpenAI-412991?style=flat-square&logo=openai&logoColor=white)

### Testing
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)

</div>

### Detalle del stack

| Categoría | Tecnología | Versión / Detalles |
|-----------|-----------|-------------------|
| 🐍 Lenguaje Backend | Python | 3.12 (imagen `python:3.12-slim`) |
| ⚡ Framework API | FastAPI | REST + WebSocket, async, OpenAPI docs |
| 📱 Framework Mobile | Flutter | Dart; se compila para Android y web |
| ⌚ App de reloj | Kotlin + Wear OS | Pulso, SpO₂ y detección de caídas; envío directo al backend |
| 🗄️ Base de datos | PostgreSQL 16 | Datos clínicos, transacciones y telemetría (tabla particionada) |
| ☁️ Cloud | Microsoft Azure | VM Ubuntu con docker compose |
| 🌐 Entrada pública | Cloudflare Tunnel | HTTPS sin abrir puertos de la VM |
| 🐳 Contenedores | Docker + docker-compose | API, tareas programadas, avisos y base |
| 🔐 Autenticación | JWT | Access token corto + refresh rotatorio con detección de reuso |
| 🤖 IA Generativa | NVIDIA Nemotron vía API compatible con OpenAI | Asistente sobre el expediente; también soporta Azure OpenAI |
| 📄 OCR | Tesseract / NVIDIA Nemotron Parse | Configurable con `OCR_PROVIDER`: `tesseract` (local) o `nvidia_parse` |
| 🧪 Testing Backend | Scripts de integración propios | Corren contra PostgreSQL real (`tests/correr.py`) |
| 🧪 Testing API | Swagger UI (`/docs`) y cliente `/test` | Pruebas manuales de la API en desarrollo |
| 🔒 Seguridad | DevSecOps | CI en GitHub Actions, auditoría de seguridad y Dependabot |

---

## 📐 Metodología

El proyecto sigue el **modelo de desarrollo en Cascada (Waterfall)**, elegido por la claridad y estabilidad de los requerimientos definidos desde el inicio del proyecto.

```
   S1─S3        S4─S6       S7─S11      S12─S14     S15─S16     S17─S18
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
│ Análisis │─►│ Diseño   │─►│  Impl.   │─►│  Impl.   │─►│ Pruebas  │─►│Despliegue│
│    y     │ │   del    │ │ Backend  │ │ Frontend │ │          │ │          │
│Requisitos│ │ Sistema  │ │  e IA    │ │          │ │          │ │          │
└──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘
```

### Etapas detalladas

| Etapa | Semanas | Actividades principales |
|-------|---------|------------------------|
| 📋 **Análisis y Definición de Requisitos** | S1 – S3 | ERS simplificado, alcance MVP, casos de uso, requisitos funcionales y no funcionales |
| 📐 **Diseño del Sistema** | S4 – S6 | Arquitectura Azure, modelo ER en PostgreSQL, diagramas UML (clases, secuencia, casos de uso) |
| ⚙️ **Implementación Backend e IA** | S7 – S11 | FastAPI, integración LLMs, OCR, simulador Wearable, API REST completa |
| 📱 **Implementación Frontend** | S12 – S14 | Flutter apps (3 roles), módulo "Director Musical", integración con API |
| 🧪 **Pruebas** | S15 – S16 | Unitarias (Flutter), integración contra PostgreSQL real y seguridad. Las de rendimiento (p95 <500ms) quedaron pendientes |
| 🚀 **Despliegue** | S17 – S18 | Docker, Microsoft Azure (VM + Cloudflare Tunnel), Manual Técnico, presentación a comisión evaluadora |

---

## 📅 Carta Gantt

> Duración total del proyecto: **18 semanas**

| Actividad | **Fase 1 (S1-S4)** | | | | **Fase 2 (S5-S16)** | | | | | | | | | | | | **Fase 3 (S17-S18)** | |
|-----------|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| | **1** | **2** | **3** | **4** | **5** | **6** | **7** | **8** | **9** | **10** | **11** | **12** | **13** | **14** | **15** | **16** | **17** | **18** |
| **Análisis y ERS (Requisitos)** | 🟦 | 🟦 | 🟦 | | | | | | | | | | | | | | | |
| **Diseño de Arquitectura y UML** | | | | 🟩 | 🟩 | 🟩 | | | | | | | | | | | | |
| **Implementación: Backend e IA** | | | | | | | 🟨 | 🟨 | 🟨 | 🟨 | 🟨 | | | | | | | |
| **Implementación: Frontend Flutter** | | | | | | | | | | | | 🟧 | 🟧 | 🟧 | | | | |
| **Plan de Pruebas y Certificación** | | | | | | | | | | | | | | | 🟥 | 🟥 | | |
| **Empaquetado Docker y Despliegue** | | | | | | | | | | | | | | | | | 🟪 | |
| **Elaboración de Evidencias (Documental)** | 🟫 | | | 🟫 | | | | | 🟫 | | | | | | 🟫 | | 🟫 | 🟫 |

**Leyenda:** 🟦 Análisis y ERS · 🟩 Diseño de Arquitectura y UML · 🟨 Implementación Backend e IA · 🟧 Implementación Frontend Flutter · 🟥 Pruebas y Certificación · 🟪 Empaquetado y Despliegue · 🟫 Elaboración de Evidencias

---

## 📦 Fases del Proyecto

### Fase 1 — Definición del Proyecto ✅

> **Estado:** Completada | **Naturaleza:** Formativa (0% nota final)

Definición completa de la idea de proyecto, equipo, roles, objetivos, metodología y plan de trabajo.

### Fase 2 — Diseño y Desarrollo ✅

> **Estado:** Completada

Arquitectura definitiva del sistema en Azure, modelo Entidad-Relación completo en PostgreSQL, diagramas UML, normalización hasta 3FN, diccionario de datos y desarrollo del backend/frontend.

**Entregables (avance):**

- ✅ ERS simplificado (base Fase 1)
- ✅ Documento de requerimientos funcionales
- ✅ Modelo relacional definitivo + diccionario de datos
- ✅ Normalización hasta 3FN y análisis de decisiones de diseño
- ✅ Esquema SQL completo + diagrama ER
- ✅ Backend FastAPI integrado con el frontend Flutter

### Fase 3 — Cierre, Pruebas y Despliegue ✅

> **Estado:** Entregada

Pruebas automatizadas del backend y de la aplicación con integración continua en GitHub Actions, auditoría de seguridad (DevSecOps), containerización con Docker y despliegue de demostración en una máquina virtual de Azure. Quedan como proyección las pruebas de carga (p95 <500ms) y el despliegue permanente en Azure Container Apps.

---

## 📂 Estructura del Código

Esta carpeta (`Fase 2/Evidencias Proyecto/Evidencias de sistema/`) contiene el código fuente fullstack de AgeCare:

```
Fase 2/Evidencias Proyecto/Evidencias de sistema/
│
├── 📁 backend/                 # API FastAPI + PostgreSQL
│   ├── api/
│   │   ├── app/
│   │   │   ├── routers/        # auth, patients, vitals, medications, alerts, health
│   │   │   ├── config.py · db.py · deps.py · errors.py · security.py
│   │   │   └── main.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── sql/                    # Esquema normalizado + seed de desarrollo
│   ├── docker-compose.yml
│   └── .env.example
│
├── 📁 frontend/                # App Flutter (familiar, cuidadora, adulto mayor)
│   ├── lib/
│   │   ├── core/               # Config, red (Dio), tema, router, widgets
│   │   └── features/           # auth, home, patients, health, medications,
│   │                           # alerts, comms, documents, marketplace, etc.
│   ├── assets/                 # Logo e imágenes de marca
│   ├── android/ · ios/ · web/  # Plataformas
│   ├── test/                   # Pruebas de widget y repositorios
│   └── pubspec.yaml
│
├── 📁 watch_app/               # App de reloj (Wear OS, Kotlin)
│   └── app/src/main/           # HeartRateService · VitalsUploader · MainActivity
│
└── 📄 README.md                # Este documento (incluye guía de ejecución y pruebas)
```

---

## ⚙️ Instalación y Ejecución

### Prerrequisitos

```bash
Python 3.11+
Flutter 3.x
Docker 24+ (o Podman)
PostgreSQL 16+
```

### Backend (FastAPI + PostgreSQL)

```bash
cd backend
# Configurar variables de entorno (nunca subas el .env real)
cp .env.example .env
# Edita .env con tus credenciales locales y un JWT_SECRET propio

# Levantar la base de datos y la API con Docker/Podman
docker compose up -d db api      # o: podman compose up -d db api

# Servicios disponibles:
#   - API Backend: http://localhost:8000
#   - Docs API:    http://localhost:8000/docs
#   - PostgreSQL:  localhost:5432
```

**Con los servicios de fondo** (lo que se usa para probar la app completa):

```bash
docker compose up -d --build db api mantenimiento avisos
```

| Servicio | Qué hace |
|----------|----------|
| `db` | PostgreSQL 16 con los datos de la app |
| `api` | La API FastAPI; al partir aplica las migraciones de `sql/` |
| `mantenimiento` | Cada hora marca las dosis vencidas, avisa mediciones fuera de rango y limpia subidas abandonadas |
| `avisos` | Cada 30 segundos manda al teléfono las alertas pendientes y reavisa las críticas sin atender (RF-52) |

`--build` hace falta después de un `git pull` que cambió el backend: sin él
Docker sigue usando la imagen anterior.

#### Instalar las dependencias de Python (local, sin Docker)

> 💡 Si al correr un script de Python sale `ModuleNotFoundError` (por ejemplo
> `No module named 'fastapi'` o `'slowapi'`), es porque faltan las dependencias
> instaladas. No edites `requirements.txt`: ya está completo, solo hay que
> instalarlo. Suele pasar tras un `git pull` que agregó una dependencia nueva.

```bash
cd backend/api

# Crear y activar el entorno virtual (una sola vez)
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Instalar las dependencias (repetir tras cada pull que agregue alguna)
pip install -r requirements.txt
```

#### Problemas comunes en Windows

| Síntoma | Causa | Solución |
|---------|-------|----------|
| El contenedor `agecare-api` se reinicia sin parar y el log dice `bad interpreter` o `\r: command not found` | Los `.sh` se bajaron con fin de línea CRLF | Desde que existe `.gitattributes` se bajan en LF. En un clon anterior: `git rm --cached -r . -q && git reset --hard` (descarta cambios sin commitear) |
| `flutter` no se reconoce como comando | Flutter no está en el PATH | `setx PATH "%PATH%;%USERPROFILE%\flutter\bin"` y abrir una terminal nueva |
| La API no puede entrar a la base (`password authentication failed`) | El volumen `pgdata` se creó con otra contraseña que la del `.env` | `docker exec agecare-db psql -U agecare -c "ALTER USER agecare WITH PASSWORD '<la del .env>';"` o borrar el volumen con `docker compose down -v` (pierde los datos) |

> 🧾 **OCR de recetas:** se elige con `OCR_PROVIDER`. Con `tesseract` la imagen de
> Docker ya trae el binario; sin Docker hay que instalarlo
> (`sudo apt-get install -y tesseract-ocr tesseract-ocr-spa`). Con `nvidia_parse`
> se usa NVIDIA Nemotron Parse y hace falta `OCR_API_KEY` (o `ASSISTANT_API_KEY`).

#### Pruebas del backend

Son pruebas de integración: cada archivo de `tests/` habla con la base real,
así que necesitan la base levantada y el esquema aplicado (basta con haber
levantado `db` y `api` una vez).

```bash
cd backend/api
source .venv/bin/activate        # Windows: .venv\Scripts\activate

python tests/correr.py                       # todas
python tests/correr.py adherencia musica     # solo las que contienen esas palabras
```

La conexión sale de las mismas variables que usa la API (`POSTGRES_HOST`,
`POSTGRES_PORT`, `POSTGRES_USER`...). Cada archivo corre en su propio proceso:
si uno falla, los demás siguen, y el resultado final dice cuántos pasaron.

### Frontend (Flutter)

```bash
cd frontend
flutter pub get

# Modo demo (sin backend, datos simulados en memoria)
flutter run --dart-define=USE_MOCKS=true

# Conectado al backend local
flutter run -d chrome \
  --dart-define=USE_MOCKS=false \
  --dart-define=API_BASE_URL=http://localhost:8000
```

**Prueba en un teléfono Android por USB** (reenvía el puerto por el cable):

```bash
adb reverse tcp:8000 tcp:8000
flutter run \
  --dart-define=USE_MOCKS=false \
  --dart-define=API_BASE_URL=http://localhost:8000
```

**Credenciales del seed de desarrollo:**

| Rol | Correo | Contraseña |
|-----|--------|------------|
| Familiar | `familiar@agecare.cl` | `agecare123` |
| Cuidadora | `cuidadora@agecare.cl` | `agecare123` |
| Médica | `doctora@agecare.cl` | `agecare123` |
| Adulto mayor | `adultomayor@agecare.cl` | `agecare123` |
| Administrador (panel) | `administrador@agecare.cl` | `agecare123` |

**Revisar la app antes de subir cambios** (lo mismo que corre el CI):

```bash
cd frontend
flutter analyze   # tiene que decir "No issues found!": el CI falla hasta por un aviso (info)
flutter test      # todas las pruebas
```

**Micrófono y dictado por voz:** las notas de voz del chat y el botón de dictar
(chat y asistente, RF-64) usan el micrófono. En Chrome hay que permitirlo la
primera vez (ícono del candado en la barra de direcciones). El dictado usa el
reconocimiento de voz del navegador o del teléfono, así que funciona en Chrome,
Android e iOS, pero no en Firefox. El Director Musical del adulto mayor no usa
el micrófono: guarda solo las notas tocadas.

---

## 🔐 Seguridad

AgeCare se construye con enfoque **DevSecOps**: la seguridad no es una capa que se
añade al final, sino un control que acompaña cada cambio. Las garantías base del
sistema son:

| Mecanismo | Descripción |
|-----------|-------------|
| 🔑 **JWT** | Autenticación stateless con tokens firmados (HS256) y rotación de refresh tokens con detección de reuso |
| 🧱 **Reconocimiento estricto de entrada (LangSec)** | Todo input se valida contra un esquema tipado (Pydantic) en el borde, antes de procesarse; los enums cierran los valores aceptados |
| 🏥 **RBAC por recurso** | Autorización por membresía viva en cada paciente (`patient_members`), no solo por rol global |
| 🚦 **Rate limiting** | Límite por IP en login, refresh, vinculación de dispositivos, SOS e IA/voz (SlowAPI) |
| 🗄️ **SQL parametrizado** | Todas las consultas usan parámetros; el SQL dinámico solo compone identificadores desde listas blancas del servidor |
| 📋 **Auditoría** | Registro de acciones críticas sobre datos clínicos |

> ⚠️ Los datos de salud de adultos mayores se tratan conforme a estándares de
> privacidad y protección de datos sensibles. El archivo `.env` con credenciales
> reales **nunca** se versiona (está en `.gitignore`).

### 🛡️ Auditoría de seguridad ofensiva (Red Team + DevSecOps)

Dado que gran parte del código se produjo con asistencia de **IA generativa**, se
realizó una **auditoría de seguridad ofensiva** sobre todo el monorepo, con el
criterio de que *el código asistido por IA es verosímil pero no confiable por
defecto*: compila, luce idiomático y suele traer controles "de fachada" (un
chequeo que existe pero que nada activa, una validación por lista negra, un
secreto de ejemplo que se cuela a producción). Esos son precisamente los patrones
que un atacante busca.

**Marcos aplicados:** OWASP Top 10 (web), OWASP API Security Top 10, OWASP Mobile
Top 10, revisión de CVE de dependencias, endurecimiento de contenedores y
principios **LangSec** (*Language-theoretic Security*: reconocer por completo el
lenguaje de entrada antes de procesarlo, y rechazar lo ambiguo).

#### Cómo se aplica el estándar en un monorepo como el nuestro

El repo mezcla documentación académica, backend Python, frontend Dart, app de
reloj Kotlin, SQL e infraestructura. La auditoría se organizó **por superficie de
ataque y límite de confianza**, no por carpeta:

- **Borde HTTP (backend):** autenticación, sesiones, autorización por recurso
  (IDOR/BOLA), inyección SQL, SSRF, manejo de archivos, rate limiting.
- **Cliente (frontend/app):** almacenamiento de tokens, secretos embebidos,
  comunicación en claro, apertura de URLs/esquemas, logging sensible.
- **Cadena de suministro:** CVE de dependencias (`requirements.txt`, `pubspec.yaml`).
- **Infraestructura:** `Dockerfile`, `docker-compose.yml`, manejo de secretos.
- **Fuera de alcance de código:** la documentación y las evidencias no se auditan
  como software, pero sí se verifica que no filtren secretos.

Cada hallazgo exige un **límite de confianza real cruzado** (un principal de menor
privilegio, un recurso afectado y un resultado concreto); no se reportan "malas
prácticas" sin impacto demostrable. Los fixes son el cambio mínimo que restablece
la invariante en el último punto de decisión confiable.

#### Hallazgos y remediación

| ID | Hallazgo | Marco | Severidad | Estado |
|----|----------|-------|:---------:|:------:|
| **F1** | Bloqueo por intentos del código de vinculación era cosmético (`attempts` nunca se incrementaba) | A07 / API | 🔴 Crítico | ✅ Corregido |
| **F2** | API key de proveedor de IA viva en `.env` del working tree / respaldos | A05 | 🟠 Alto | 🔑 Rotación (operativa) |
| **F3** | Sin rate limiting en toda la API (fuerza bruta y abuso de recursos) | A07 / API4 | 🟠 Alto | ✅ Corregido |
| **F4** | Login sin freno a intentos fallidos | A07 | 🟠 Alto | ✅ Corregido |
| **F5** | Secreto JWT por defecto con *fallback silencioso* en config y compose | A02 / A05 | 🟠 Alto | ✅ Corregido |
| **F6** | Dependencias con CVE: `python-jose 3.3.0 → 3.5.0`, `python-multipart 0.0.12 → 0.0.31` (DoS de parser — caso LangSec) | A06 | 🟡 Medio | ✅ Corregido |
| **F7** | Tokens de sesión en `localStorage` (Flutter Web) | Mobile M9 | 🟡 Medio | 📋 Planificado |
| **F8** | Rol `caregiver` puede recetar/editar/suspender medicación | A01 / API5 | 🟡 Medio | ✅ Corregido: crear, editar y discontinuar medicamentos y tratamientos exige rol `doctor` habilitado |
| **F9** | Las cuentas de demostración (clave `agecare123`, publicada en este README y en los `.sql`) existen en toda base nueva, incluida la de producción; una de ellas es personal (`is_staff`) y abre el panel de administración | A07 / A05 | 🔴 Crítico | ✅ Corregido con `AGECARE_ENV=production` (ver abajo) |
| **F10** | Detrás de Cloudflare Tunnel el rate limiting veía siempre la IP de `cloudflared`: los límites eran globales (10 logins/min para toda la plataforma) y el registro de accesos guardaba la misma IP para todos | A04 / API4 | 🟠 Alto | ✅ Corregido con `RATE_LIMIT_TRUSTED_PROXIES` |
| **F11** | El WebSocket del chat solo miraba la membresía: un médico con habilitación revocada, una cuenta desactivada o un paciente dado de baja seguían teniendo chat en tiempo real | A01 / API1 | 🟠 Alto | ✅ Corregido |
| **F12** | Dos renovaciones simultáneas con el mismo refresh token rotaban las dos (carrera); una cuenta desactivada seguía renovando su sesión | A07 | 🟡 Medio | ✅ Corregido |
| **F13** | Enumeración de correos por tiempo de respuesta del login (bcrypt solo si el correo existía) | A07 | 🟡 Medio | ✅ Corregido |
| **F14** | Sin cabeceras de seguridad (`nosniff`, `X-Frame-Options`, `Referrer-Policy`) ni `no-store` en respuestas con datos de salud | A05 | 🟡 Medio | ✅ Corregido |
| **F15** | `/docs`, `/openapi.json` y el cliente `/test` publicados también en producción; CORS `*` fijo en código | A05 | 🔵 Bajo | ✅ Configurable (`AGECARE_EXPOSE_DOCS`, `CORS_ALLOW_ORIGINS`) |
| **F16** | El token del chat viaja en la URL del WebSocket (`?token=`) y puede quedar en logs de proxies | A02 | 🔵 Bajo | 📋 Planificado: enviarlo en el primer mensaje o en `Sec-WebSocket-Protocol` (requiere cambio en la app) |
| **F17** | Un token de servicio de Cloudflare Access compilado en la app (`CF_ACCESS_CLIENT_SECRET`) no es secreto: cualquiera lo extrae del binario o del JS | A05 | 🔵 Bajo | 📋 Operativo: usar Access solo para entornos internos, no como control de la app pública |

**Verificado y sin hallazgos** (defensa ya correcta): inyección SQL (parametrización
+ listas blancas), IDOR/BOLA a nivel de objeto en los routers HTTP, SSRF (las URLs
salientes solo provienen de configuración, no de entrada del usuario), inyección de
comandos y deserialización (ausentes), rotación y detección de reuso de refresh
tokens, hashing de contraseñas (bcrypt) y de tokens (SHA-256), y la *no*
explotabilidad del `alg:none` / confusión de algoritmos de `python-jose` porque el
código fija `algorithms=["HS256"]` de forma explícita.

#### Correcciones aplicadas en esta entrega

- **F1 — Conteo real de intentos del código de vinculación** (`routers/devices.py`):
  cada intento fallido sobre un código vigente incrementa `attempts` (capado en el
  máximo para no violar el `CHECK` de la tabla) y lo bloquea con `429`. La defensa
  contra la fuerza bruta *ciega* (sin conocer el paciente) la aporta el rate limiting
  por IP de F3, porque un código errado no coincide con ninguna fila y no habría
  contador que tocar — las dos capas se complementan.
- **F3 / F4 — Rate limiting por IP** (`app/ratelimit.py`, `app/main.py`): SlowAPI con
  límites por endpoint sensible (login, refresh, vinculación, SOS, IA/voz), con el
  error traducido al formato estándar (`RATE_LIMITED`, `429`).
- **F5 — Arranque seguro del secreto JWT** (`app/config.py`, `app/main.py`,
  `docker-compose.yml`): la API **se niega a arrancar** si `JWT_SECRET` falta, es el
  valor por defecto del repo o es demasiado corto. Se eliminó el `fallback` silencioso
  del `docker-compose`. Mejor no servir que servir firmando con un secreto público.
- **F6 — Actualización de dependencias con CVE** (`requirements.txt`): `python-jose`
  `3.3.0 → 3.5.0` (CVE-2024-33663/33664, el *JWT bomb* por JWE) y `python-multipart`
  `0.0.12 → 0.0.31` (serie de CVE de DoS del parser: ReDoS de `Content-Type`,
  preámbulo/epílogo, cabeceras sin límite, `Content-Length` negativo). Son fallos
  **LangSec** de libro: parsers que aceptan entrada malformada y colapsan; la versión
  nueva es un reconocedor más estricto. No se actualizó a ciegas — se reconstruyó la
  imagen y se validó auth (login/refresh/me) y subida multipart contra Postgres real
  antes de fijar las versiones, sin regresiones.

> **Validación:** los fixes se probaron contra el backend real (contenedores levantados):
> arranque rechazado sin secreto, login cortado al superar el límite, uso legítimo intacto
> tras la ventana, y el contador de intentos clavándose en el máximo sin romper el esquema.
> Lo que **no** se pudo validar sin un despliegue productivo (config de secretos, DoS bajo
> carga de F6, CSP del hosting web) queda señalado explícitamente en el informe de auditoría.

#### Correcciones de la auditoría de cierre (F9 a F15)

- **F9 — Cuentas de demostración en producción** (`app/produccion.py`, `app/deps.py`,
  `routers/auth.py`, `routers/chat.py`): con `AGECARE_ENV=production`, una cuenta cuya
  clave sigue siendo la de las semillas (se reconoce por el hash publicado en el repo)
  no recibe tokens al iniciar sesión, sus sesiones ya abiertas dejan de servir (403
  `DEMO_ACCOUNT_DISABLED`) y no renueva. No se borra nada: en cuanto se le cambia la
  clave, vuelve a funcionar. Al arrancar, la API avisa en el log cuántas quedan.
  `test_produccion.py` además falla si alguien agrega una semilla con otro hash.
- **F10 — IP real detrás del túnel** (`app/ratelimit.py`): la cabecera
  `CF-Connecting-IP` (o el último salto de `X-Forwarded-For`) solo se cree si la
  conexión viene de una red declarada en `RATE_LIMIT_TRUSTED_PROXIES`. Desde cualquier
  otro origen se ignora, porque es falsificable. La misma IP alimenta el registro de
  accesos (RNF-14).
- **F11 — WebSocket con las mismas reglas que el HTTP** (`routers/chat.py`): cuenta
  activa, paciente vigente, médico habilitado y cuenta no demo en producción.
- **F12 — Refresh** (`routers/auth.py`): la rotación es un `UPDATE … WHERE revoked_at IS
  NULL RETURNING`, así que de dos peticiones simultáneas solo una gana; la otra se trata
  como reuso y anula la familia. Una cuenta desactivada no renueva.
- **F13 — Login de tiempo constante**: si el correo no existe se verifica igual un hash
  señuelo.
- **F14 — Cabeceras** (`app/main.py`): `nosniff`, `X-Frame-Options: DENY`,
  `Referrer-Policy: no-referrer` en toda respuesta y `Cache-Control: no-store` en
  `/api/v1` (los archivos conservan su `private, max-age=300`). Sin CSP a propósito: una
  CSP mal ajustada deja Flutter Web en blanco. HSTS lo pone Cloudflare.
- **F15 — Herramientas de desarrollo**: en producción `/docs`, `/openapi.json` y `/test`
  no se registran, salvo `AGECARE_EXPOSE_DOCS=true` (útil para una demostración).

Pruebas nuevas: `test_produccion.py`, `test_seguridad_cierre.py` y
`test_chat_ws_acceso.py`. Todo el resto de la suite sigue igual.

**Para activarlo en la VM de producción**, agregar al `.env` del backend:

```bash
AGECARE_ENV=production
RATE_LIMIT_TRUSTED_PROXIES=172.16.0.0/12   # red interna de Docker, donde vive cloudflared
CORS_ALLOW_ORIGINS=https://<dominio-de-la-app>
# AGECARE_EXPOSE_DOCS=true                 # solo si se quiere mostrar /docs
```

Las cuentas demo no se recuperan por correo en producción (sus direcciones @agecare.cl no son buzones del equipo): si alguna debe seguir en uso, se le asigna una clave nueva en la base o desde el panel.

#### Nota sobre desarrollo asistido por IA

El uso de IA aceleró la construcción, pero introdujo una clase de riesgo propia:
controles que *parecen* implementados. F1 es el caso de libro — el comentario, el
`CHECK` en SQL y el chequeo en Python afirmaban un bloqueo que **nunca se ejecutaba**.
Por eso la postura del proyecto es tratar todo código generado como no confiable hasta
auditarlo, y verificar el comportamiento contra el sistema real, no contra lo que el
código dice que hace.

*Auditoría y remediación: **Javier Cerna (jaacern)** — rol Tech Lead · DevSecOps · Red Team.*

---

## 🧭 Limitaciones conocidas y trabajo futuro

Lo que el sistema todavía no hace, o hace de forma más simple que el diseño
objetivo. Se declara a propósito: es la lista de deuda técnica conocida.

| Área | Estado actual | Trabajo futuro |
|------|---------------|----------------|
| Infraestructura | Una VM con docker compose; un único punto de falla | Azure Container Apps con réplicas e infraestructura como código (Bicep o Terraform) |
| Telemetría | En PostgreSQL, tabla particionada por tiempo | Evaluar una base de series de tiempo o NoSQL si el volumen lo exige |
| Archivos y respaldos | Disco local de la VM; respaldo diario en la misma VM | Azure Blob Storage (el adaptador ya existe) y respaldos fuera de la VM |
| Arquitectura de software | Monolito modular; SQL y reglas de negocio dentro de los routers | Separar capa de dominio y de persistencia; dividir los routers más grandes |
| Modelo de medicación | Conviven `medications` (modelo viejo) y `treatments` (oficial) | Retirar el modelo viejo cuando no queden dosis históricas que lo usen |
| Datos de demostración | Las semillas viven junto a las migraciones de esquema; en producción sus cuentas quedan bloqueadas (F9), pero las filas existen | Separarlas en otra carpeta para que no corran en producción |
| Escalabilidad | Rate limiting en memoria; el chat abre una conexión a la base por cliente | Redis para el rate limiting y un broker para el chat |
| Observabilidad | Logs de contenedor | Logs estructurados, métricas y alertas de operación |
| Pruebas | Integración contra PostgreSQL real con un runner propio | Pytest con fixtures aisladas y pruebas de frontend y extremo a extremo |
| Notificaciones en web | Sin push en la versión web | Configurar Firebase para web |

---

## 📖 Documentación Adicional

| Documento | Descripción | Estado |
|-----------|-------------|:------:|
| 📋 ERS (Especificación de Requisitos) | Requisitos funcionales y no funcionales del sistema | ✅ Fase 2 |
| 📐 Arquitectura del Sistema | Diagrama detallado de componentes y flujos | ✅ Fase 2 |
| 🗄️ Modelo de Datos | Esquema ER completo de PostgreSQL + diccionario de datos | ✅ Fase 2 |
| 🧪 Guía de Pruebas | Ver [Instalación y Ejecución](#️-instalación-y-ejecución) → *Backend en local sin Docker* | ✅ Fase 2 |
| 📊 Diagramas UML | Casos de uso, clases y secuencia | 🔄 En progreso |
| 📖 Manual Técnico | Guía de despliegue y operación: este README, sección [Instalación y Ejecución](#️-instalación-y-ejecución) | ✅ Cierre |
| 🎤 Presentación Final | Presentación para comisión evaluadora | ⏳ Pendiente |

---

<div align="center">

---

**AgeCare** · Capstone APT122 · Grupo 1 · Sección 003D
Ingeniería en Informática · Sede San Andrés · **Duoc UC** · 2026

*Cuidando a quienes cuidaron de nosotros* 💙

---

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/a/aa/Logo_DuocUC.svg/3840px-Logo_DuocUC.svg.png" alt="Duoc UC" width="120"/>

</div>
