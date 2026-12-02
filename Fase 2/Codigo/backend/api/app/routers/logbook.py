"""Bitacora de cuidado: observaciones, incidentes, relevo y turno.

Cubre los endpoints que la aplicacion ya consume:

    GET  /patients/{id}/observations
    POST /patients/{id}/observations
    POST /patients/{id}/incidents
    GET  /patients/{id}/handover-notes
    POST /patients/{id}/handover-notes
    POST /patients/{id}/checkin

La aplicacion manda las categorias y los tipos con la etiqueta que muestra
en pantalla, en espanol, mientras la base guarda codigos de una lista
cerrada. La traduccion ocurre aca: el CHECK del motor es lo que mantiene la
columna analizable, y la pantalla no tiene por que saber de codigos.
"""
import json
import re
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, Request
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.avisos import despachar
from app.db import get_db
from app.deps import PatientContext, get_patient_member
from app.errors import ApiError
from app.ratelimit import ip_para_registro
from app.idempotencia import Idem, idempotencia
# ahora() entra con nombre propio: 'ahora' ya se usa como variable.
from app.fechas import ahora as ahora_local
from app.fechas import zona

router = APIRouter(prefix="/api/v1", tags=["logbook"])

_UUID = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)


def _texto_con_contenido(valor: str) -> str:
    """Recorta y exige que quede algo.

    min_length no alcanza: un texto de solo espacios lo pasa, y las columnas
    de la base tienen CHECK btrim(...) <> '', asi que el motor lo rechaza
    despues y el usuario recibe un 500 en vez de saber que le falto escribir.
    """
    limpio = valor.strip()
    if not limpio:
        raise ValueError("No puede quedar vacio.")
    return limpio


# ---------------------------------------------------------------------------
# Traduccion entre lo que manda la aplicacion y lo que guarda la base
# ---------------------------------------------------------------------------
def _sin_tildes(s: str) -> str:
    """Minusculas, sin tildes y sin enes, para comparar etiquetas.

    La pantalla manda 'Alimentación' con tilde y 'Sueño' con ene. Comparar
    el texto crudo obligaria a repetir cada etiqueta con y sin acento, y
    cualquier cambio de mayuscula en la pantalla romperia el mapeo sin que
    nadie se entere.
    """
    tabla = str.maketrans("áàäâãéèëêíìïîóòöôõúùüûñç",
                          "aaaaaeeeeiiiiooooouuuunc")
    return s.strip().lower().translate(tabla)


_CATEGORIA = {
    "alimentacion": "food",
    "animo":        "mood",
    "sueno":        "sleep",
    "movilidad":    "mobility",
    "higiene":      "hygiene",
    "general":      "other",
    "dolor":        "pain",
    "medicacion":   "medication",
    "visita":       "visit",
}
_CATEGORIAS_BASE = {"mood", "food", "hygiene", "sleep", "mobility", "pain",
                    "medication", "visit", "other"}


def _resolver_categoria(valor: str | None) -> str:
    if valor is None or not valor.strip():
        return "other"
    plano = _sin_tildes(valor)
    if plano in _CATEGORIAS_BASE:
        return plano
    resuelta = _CATEGORIA.get(plano)
    if resuelta is None:
        raise ApiError(
            status_code=422, code="VALIDATION_ERROR",
            message="Esa categoria de observacion no existe.",
            details=[{"field": "category", "message": f"Valor recibido: {valor}."}],
        )
    return resuelta


# ---------------------------------------------------------------------------
# Piezas compartidas
# ---------------------------------------------------------------------------
async def _registrar_lectura(db: AsyncSession, ctx: PatientContext,
                             request: Request, *, seccion: str,
                             entity_id: str | None = None) -> None:
    """Deja constancia de una lectura del expediente (RNF-14)."""
    await db.execute(
        text(
            """
            INSERT INTO record_access_log (
                patient_id, user_id, role, section, entity_id,
                ip_address, user_agent
            ) VALUES (:pid, :uid, :role, :sec, :eid, :ip, :ua)
            """
        ),
        {
            "pid": ctx.patient_id, "uid": ctx.user.user_id, "role": ctx.role,
            "sec": seccion, "eid": entity_id,
            "ip": ip_para_registro(request),
            "ua": (request.headers.get("user-agent") or "")[:300] or None,
        },
    )


async def _archivo_del_paciente(db: AsyncSession, media_url: str | None,
                                patient_id: str) -> str | None:
    """Traduce el media_url que manda la aplicacion al id del archivo.

    La aplicacion guarda la URL que recibio al subir, no el id. Se exige que
    el archivo exista, este almacenado y sea de ESTE paciente: sin eso una
    observacion podria quedar apuntando a la foto del expediente de otro.
    """
    if media_url is None or not media_url.strip():
        return None

    encontrado = _UUID.search(media_url)
    if encontrado is None:
        raise ApiError(
            status_code=422, code="VALIDATION_ERROR",
            message="La referencia del archivo adjunto no es valida.",
            details=[{"field": "media_url", "message": f"Valor recibido: {media_url}."}],
        )
    file_id = encontrado.group(0)

    fila = (
        await db.execute(
            text(
                """
                SELECT 1
                FROM files
                WHERE id = :fid
                  AND patient_id = :pid
                  AND scope = 'patient'
                  AND status = 'stored'
                """
            ),
            {"fid": file_id, "pid": patient_id},
        )
    ).first()
    if fila is None:
        raise ApiError(
            status_code=422, code="VALIDATION_ERROR",
            message="El archivo adjunto no existe o no pertenece a este paciente.",
            details=[{"field": "media_url", "message": f"Archivo: {file_id}."}],
        )
    return file_id


def _media_url(file_id: str | None) -> str | None:
    if file_id is None:
        return None
    from app.storage import get_storage
    return get_storage().file_url(file_id=str(file_id), storage_key="")


# ---------------------------------------------------------------------------
# Observaciones (RF-34, RF-35)
# ---------------------------------------------------------------------------
class ObservationOut(BaseModel):
    id:          UUID
    text:        str
    category:    str
    media_url:   str | None
    created_at:  datetime
    author_name: str


class ObservationsOut(BaseModel):
    items: list[ObservationOut]


class ObservationIn(BaseModel):
    text:      str = Field(min_length=1, max_length=1000)
    category:  str | None = None
    media_url: str | None = None

    _limpiar = field_validator("text")(_texto_con_contenido)


@router.get("/patients/{patient_id}/observations",
            response_model=ObservationsOut)
async def list_observations(
    request: Request,
    ctx: PatientContext = Depends(get_patient_member()),
    db: AsyncSession = Depends(get_db),
):
    """Bitacora del paciente, lo mas reciente primero (RF-35)."""
    filas = (
        await db.execute(
            text(
                """
                SELECT o.id, o.note, o.category, o.photo_file_id,
                       o.observed_at, u.full_name
                FROM care_observations o
                JOIN users u ON u.id = o.author_id
                WHERE o.patient_id = :pid
                  AND o.deleted_at IS NULL
                ORDER BY o.observed_at DESC
                LIMIT 200
                """
            ),
            {"pid": ctx.patient_id},
        )
    ).mappings().all()

    await _registrar_lectura(db, ctx, request, seccion="logbook")
    await db.commit()

    return ObservationsOut(items=[
        ObservationOut(
            id=f["id"],
            text=f["note"],
            category=f["category"],
            media_url=_media_url(f["photo_file_id"]),
            created_at=f["observed_at"],
            author_name=f["full_name"],
        )
        for f in filas
    ])


@router.post("/patients/{patient_id}/observations",
             response_model=ObservationOut, status_code=201)
async def create_observation(
    payload: ObservationIn,
    ctx: PatientContext = Depends(get_patient_member(["caregiver", "family"])),
    db: AsyncSession = Depends(get_db),
    idem: Idem = Depends(idempotencia),
):
    """Registra una observacion en la bitacora (RF-34)."""
    # Reenvio de la cola de la app (RF-81): si esta accion ya se registro
    # con esta clave, se devuelve la misma respuesta sin repetirla.
    previa = await idem.previa(db, ctx.user.user_id, ObservationOut)
    if previa is not None:
        return previa

    categoria = _resolver_categoria(payload.category)
    file_id = await _archivo_del_paciente(db, payload.media_url, ctx.patient_id)

    fila = (
        await db.execute(
            text(
                """
                INSERT INTO care_observations (
                    patient_id, author_id, category, note,
                    photo_file_id, observed_at
                ) VALUES (
                    :pid, :uid, :cat, :nota, :fid, now()
                )
                RETURNING id, note, category, photo_file_id, observed_at
                """
            ),
            {
                "pid": ctx.patient_id, "uid": ctx.user.user_id,
                "cat": categoria, "nota": payload.text, "fid": file_id,
            },
        )
    ).mappings().first()
    salida = ObservationOut(
        id=fila["id"],
        text=fila["note"],
        category=fila["category"],
        media_url=_media_url(fila["photo_file_id"]),
        created_at=fila["observed_at"],
        author_name=ctx.user.full_name,
    )
    await idem.guardar(db, ctx.user.user_id, salida, status_code=201)
    await db.commit()

    return salida


# ---------------------------------------------------------------------------
# Incidentes (RF-36)
# ---------------------------------------------------------------------------
_TIPO_INCIDENTE = {
    "caida":                  "fall",
    "reaccion adversa":       "adverse_reaction",
    "fuga / desorientacion":  "wandering",
    "fuga/desorientacion":    "wandering",
    "fuga":                   "wandering",
    "desorientacion":         "disorientation",
    "golpe o lesion":         "injury",
    "lesion":                 "injury",
    "emergencia medica":      "medical_emergency",
    "agresion":               "aggression",
    "rechazo":                "refusal",
    "atragantamiento":        "choking",
    "otro":                   "other",
}
_TIPOS_BASE = {"fall", "wandering", "aggression", "refusal", "injury",
               "choking", "disorientation", "adverse_reaction",
               "medical_emergency", "other"}

# La pantalla ofrece cuatro niveles y la columna guarda cuatro. 'medium' y
# 'moderate' son el mismo nivel con otro nombre.
_SEVERIDAD = {"low": "low", "medium": "moderate", "moderate": "moderate",
              "high": "high", "critical": "critical"}

# Severidad del incidente -> severidad de la ALERTA que gatilla (ck_alerts_severity).
# low/moderate no generan alerta (quedan solo en la bitacora).
_SEV_INCIDENTE_A_ALERTA = {"high": "warning", "critical": "critical"}

# Etiqueta legible por tipo de incidente, para el titulo/detalle de la alerta.
# Sin esto la alerta mostraria el codigo interno ('adverse_reaction') al familiar.
_ETIQUETA_INCIDENTE = {
    "fall":              "Caída",
    "wandering":         "Fuga o desorientación",
    "aggression":        "Agresión",
    "refusal":           "Rechazo de cuidado",
    "injury":            "Golpe o lesión",
    "choking":           "Atragantamiento",
    "disorientation":    "Desorientación",
    "adverse_reaction":  "Reacción adversa a un medicamento",
    "medical_emergency": "Emergencia médica",
    "other":             "Incidente",
}


class IncidentIn(BaseModel):
    type:        str
    severity:    str
    description: str = Field(min_length=1, max_length=1000)
    media_url:   str | None = None

    _limpiar = field_validator("description")(_texto_con_contenido)


class IncidentOut(BaseModel):
    id:          UUID
    type:        str
    severity:    str
    description: str
    media_url:   str | None
    occurred_at: datetime
    author_name: str


@router.post("/patients/{patient_id}/incidents",
             response_model=IncidentOut, status_code=201)
async def create_incident(
    payload: IncidentIn,
    segundo_plano: BackgroundTasks,
    ctx: PatientContext = Depends(get_patient_member(["caregiver", "family"])),
    db: AsyncSession = Depends(get_db),
    idem: Idem = Depends(idempotencia),
):
    """Reporta un incidente (RF-36)."""
    # Reenvio de la cola de la app (RF-81): si esta accion ya se registro
    # con esta clave, se devuelve la misma respuesta sin repetirla.
    previa = await idem.previa(db, ctx.user.user_id, IncidentOut)
    if previa is not None:
        return previa

    plano = _sin_tildes(payload.type)
    tipo = plano if plano in _TIPOS_BASE else _TIPO_INCIDENTE.get(plano)
    if tipo is None:
        raise ApiError(
            status_code=422, code="VALIDATION_ERROR",
            message="Ese tipo de incidente no existe.",
            details=[{"field": "type", "message": f"Valor recibido: {payload.type}."}],
        )

    severidad = _SEVERIDAD.get(_sin_tildes(payload.severity))
    if severidad is None:
        raise ApiError(
            status_code=422, code="VALIDATION_ERROR",
            message="Esa severidad no es valida.",
            details=[{"field": "severity",
                      "message": "Valores aceptados: low, moderate, high, critical."}],
        )

    file_id = await _archivo_del_paciente(db, payload.media_url, ctx.patient_id)

    # Un incidente grave o critico avisa a la red de apoyo (DEF-003, RF-36). Se
    # crea PRIMERO la alerta y se enlaza en el INSERT del incidente, porque el
    # constraint ck_incidents_critical_has_alert exige que un incidente
    # 'critical' nazca con su alert_id ya presente. Los niveles low/moderate
    # quedan solo en la bitacora, sin alerta.
    etiqueta = _ETIQUETA_INCIDENTE.get(tipo, "Incidente")
    sev_alerta = _SEV_INCIDENTE_A_ALERTA.get(severidad)
    alert_id = None
    if sev_alerta is not None:
        detalle = payload.description[:500]
        alert_row = (
            await db.execute(
                text(
                    """
                    INSERT INTO alerts
                        (patient_id, type, severity, title, detail,
                         payload, dedup_key, status)
                    VALUES
                        (:pid, 'incident', :sev, :title, :detalle,
                         CAST(:payload AS jsonb), NULL, 'active')
                    RETURNING id
                    """
                ),
                {
                    "pid": ctx.patient_id,
                    "sev": sev_alerta,
                    "title": f"{etiqueta} ({ 'crítico' if severidad == 'critical' else 'grave' })",
                    "detalle": detalle,
                    "payload": json.dumps({
                        "incident_type": tipo,
                        "incident_severity": severidad,
                        "reported_by": ctx.user.full_name,
                    }),
                },
            )
        ).mappings().first()
        alert_id = alert_row["id"]

    fila = (
        await db.execute(
            text(
                """
                INSERT INTO incidents (
                    patient_id, reported_by, type, severity,
                    occurred_at, description, photo_file_id, alert_id
                ) VALUES (
                    :pid, :uid, :tipo, :sev, now(), :desc, :fid, :aid
                )
                RETURNING id, type, severity, description,
                          photo_file_id, occurred_at
                """
            ),
            {
                "pid": ctx.patient_id, "uid": ctx.user.user_id,
                "tipo": tipo, "sev": severidad,
                "desc": payload.description, "fid": file_id, "aid": alert_id,
            },
        )
    ).mappings().first()
    salida = IncidentOut(
        id=fila["id"],
        type=fila["type"],
        severity=fila["severity"],
        description=fila["description"],
        media_url=_media_url(fila["photo_file_id"]),
        occurred_at=fila["occurred_at"],
        author_name=ctx.user.full_name,
    )
    await idem.guardar(db, ctx.user.user_id, salida, status_code=201)
    await db.commit()
    # Un incidente grave o critico nacio con su alerta: el aviso al telefono
    # sale ahora, en segundo plano, y no cuando pase el repartidor.
    if alert_id is not None:
        segundo_plano.add_task(despachar)

    return salida


class IncidentListItem(BaseModel):
    id:            UUID
    type:          str
    severity:      str
    description:   str
    action_taken:  str | None
    media_url:     str | None
    occurred_at:   datetime
    author_name:   str
    alert_id:      UUID | None


class IncidentsOut(BaseModel):
    items: list[IncidentListItem]


@router.get("/patients/{patient_id}/incidents", response_model=IncidentsOut)
async def list_incidents(
    request: Request,
    ctx: PatientContext = Depends(get_patient_member()),
    db: AsyncSession = Depends(get_db),
):
    """Historial de incidentes del paciente (DEF-003, RF-36).

    Lo lee cualquier miembro del circulo de cuidado: el familiar y el medico
    tienen que poder ver que paso (una caida, una reaccion adversa), no solo
    la cuidadora que lo reporto. Orden cronologico inverso, los mas recientes
    primero, igual que la bitacora de observaciones.
    """
    rows = (
        await db.execute(
            text(
                """
                SELECT i.id, i.type, i.severity, i.description, i.action_taken,
                       i.photo_file_id, i.occurred_at, i.alert_id,
                       u.first_name || ' ' || u.last_name AS author_name
                FROM incidents i
                JOIN users u ON u.id = i.reported_by
                WHERE i.patient_id = :pid
                ORDER BY i.occurred_at DESC
                """
            ),
            {"pid": ctx.patient_id},
        )
    ).mappings().all()

    # 'logbook' es la sección válida del expediente (ck_record_access_log_section);
    # los incidentes son parte de la bitácora, no una sección propia.
    await _registrar_lectura(db, ctx, request, seccion="logbook")
    await db.commit()

    return IncidentsOut(items=[
        IncidentListItem(
            id=r["id"],
            type=r["type"],
            severity=r["severity"],
            description=r["description"],
            action_taken=r["action_taken"],
            media_url=_media_url(r["photo_file_id"]),
            occurred_at=r["occurred_at"],
            author_name=r["author_name"],
            alert_id=r["alert_id"],
        )
        for r in rows
    ])


# ---------------------------------------------------------------------------
# Notas de relevo (RF-37)
# ---------------------------------------------------------------------------
def _turno_de(momento: datetime) -> str:
    """Turno al que corresponde una hora.

    La pantalla manda solo el texto de la nota, pero shift_notes guarda la
    fecha y el turno porque la nota de relevo es de un turno: es lo que la
    cuidadora que entra tiene que leer. Se deduce de la hora, que es el
    unico dato disponible.

    Los cortes son los habituales del cuidado domiciliario, 7 a 15, 15 a 23
    y el resto noche.

    La hora es la del reloj de la pared de la casa, no la UTC. Esos cortes
    estan escritos en hora chilena, y Chile va tres horas detras: leida en
    UTC, una nota escrita a la una de la tarde caia en el turno de tarde
    cuando todavia era la manana, y una de las cinco de la madrugada caia
    en el de manana. El turno salia corrido para todos.
    """
    hora = momento.astimezone(zona()).hour
    if 7 <= hora < 15:
        return "morning"
    if 15 <= hora < 23:
        return "afternoon"
    return "night"


class HandoverIn(BaseModel):
    text:       str = Field(min_length=1, max_length=2000)
    to_user_id: UUID | None = None

    _limpiar = field_validator("text")(_texto_con_contenido)


class HandoverOut(BaseModel):
    id:          UUID
    text:        str
    author_name: str
    created_at:  datetime
    shift:       str
    shift_date:  str


class HandoversOut(BaseModel):
    items: list[HandoverOut]


@router.get("/patients/{patient_id}/handover-notes",
            response_model=HandoversOut)
async def list_handover_notes(
    request: Request,
    ctx: PatientContext = Depends(get_patient_member()),
    db: AsyncSession = Depends(get_db),
):
    """Notas de relevo del paciente, lo mas reciente primero (RF-37)."""
    filas = (
        await db.execute(
            text(
                """
                SELECT s.id, s.note, s.shift, s.shift_date, s.created_at,
                       u.full_name
                FROM shift_notes s
                JOIN users u ON u.id = s.author_id
                WHERE s.patient_id = :pid
                  AND s.deleted_at IS NULL
                ORDER BY s.shift_date DESC, s.created_at DESC
                LIMIT 200
                """
            ),
            {"pid": ctx.patient_id},
        )
    ).mappings().all()

    await _registrar_lectura(db, ctx, request, seccion="logbook")
    await db.commit()

    return HandoversOut(items=[
        HandoverOut(
            id=f["id"],
            text=f["note"],
            author_name=f["full_name"],
            created_at=f["created_at"],
            shift=f["shift"],
            shift_date=f["shift_date"].isoformat(),
        )
        for f in filas
    ])


@router.post("/patients/{patient_id}/handover-notes",
             response_model=HandoverOut, status_code=201)
async def create_handover_note(
    payload: HandoverIn,
    ctx: PatientContext = Depends(get_patient_member(["caregiver", "family"])),
    db: AsyncSession = Depends(get_db),
    idem: Idem = Depends(idempotencia),
):
    """Deja la nota de relevo del turno en curso (RF-37).

    uq_shift_notes_turno deja una sola nota por paciente, fecha y turno. Un
    segundo envio en el mismo turno no es un error del usuario ni algo que
    convenga rechazar: la cuidadora esta corrigiendo o agregando a lo que ya
    escribio. Se reemplaza el texto de esa nota.
    """
    # Reenvio de la cola de la app (RF-81): si esta accion ya se registro
    # con esta clave, se devuelve la misma respuesta sin repetirla.
    previa = await idem.previa(db, ctx.user.user_id, HandoverOut)
    if previa is not None:
        return previa

    ahora = ahora_local()
    turno = _turno_de(ahora)

    if payload.to_user_id is not None:
        # El relevo se entrega a alguien del mismo circulo. Si no se valida,
        # handover_to podria apuntar a cualquier usuario de la aplicacion.
        destino = (
            await db.execute(
                text(
                    """
                    SELECT 1
                    FROM patient_members
                    WHERE patient_id = :pid
                      AND user_id = :uid
                      AND removed_at IS NULL
                    """
                ),
                {"pid": ctx.patient_id, "uid": str(payload.to_user_id)},
            )
        ).first()
        if destino is None:
            raise ApiError(
                status_code=422, code="VALIDATION_ERROR",
                message="La persona a la que entregas el relevo no es del circulo de cuidado.",
                details=[{"field": "to_user_id",
                          "message": f"Usuario: {payload.to_user_id}."}],
            )

    fila = (
        await db.execute(
            text(
                """
                INSERT INTO shift_notes (
                    patient_id, author_id, shift_date, shift, note, handover_to
                ) VALUES (
                    -- El dia del turno sale de la zona de la conexion
                    -- (db.py). Antes decia AT TIME ZONE 'UTC': un relevo
                    -- entregado a las 21:30 en Chile se anotaba con la
                    -- fecha de manana, y el ON CONFLICT de abajo
                    -- actualizaba el turno del dia equivocado.
                    :pid, :uid, current_date, :turno,
                    :nota, :destino
                )
                ON CONFLICT (patient_id, shift_date, shift) DO UPDATE
                   SET note        = EXCLUDED.note,
                       author_id   = EXCLUDED.author_id,
                       handover_to = EXCLUDED.handover_to,
                       updated_at  = now()
                RETURNING id, note, shift, shift_date, created_at
                """
            ),
            {
                "pid": ctx.patient_id, "uid": ctx.user.user_id,
                "turno": turno, "nota": payload.text,
                "destino": str(payload.to_user_id) if payload.to_user_id else None,
            },
        )
    ).mappings().first()
    salida = HandoverOut(
        id=fila["id"],
        text=fila["note"],
        author_name=ctx.user.full_name,
        created_at=fila["created_at"],
        shift=fila["shift"],
        shift_date=fila["shift_date"].isoformat(),
    )
    await idem.guardar(db, ctx.user.user_id, salida, status_code=201)
    await db.commit()

    return salida


# ---------------------------------------------------------------------------
# Turno: entrada y salida
# ---------------------------------------------------------------------------
class CheckinIn(BaseModel):
    type: str
    lat:  float | None = Field(default=None, ge=-90, le=90)
    lng:  float | None = Field(default=None, ge=-180, le=180)


class CheckinOut(BaseModel):
    shift_status:     str
    shift_id:         UUID
    checked_in_at:    datetime
    checked_out_at:   datetime | None
    duration_seconds: int | None


@router.post("/patients/{patient_id}/checkin", response_model=CheckinOut)
async def checkin(
    payload: CheckinIn,
    ctx: PatientContext = Depends(get_patient_member(["caregiver"])),
    db: AsyncSession = Depends(get_db),
):
    """Marca entrada o salida del turno.

    El estado que la aplicacion muestra no es una columna: es si existe o no
    una fila sin cerrar. Las dos operaciones son idempotentes, porque el
    boton de la pantalla decide que mandar segun el estado que tiene en
    memoria, y ese estado puede estar viejo si la aplicacion estuvo sin
    conexion o se abrio en otro telefono.
    """
    if payload.type not in ("in", "out"):
        raise ApiError(
            status_code=422, code="VALIDATION_ERROR",
            message="El tipo de marca debe ser 'in' o 'out'.",
            details=[{"field": "type", "message": f"Valor recibido: {payload.type}."}],
        )
    if (payload.lat is None) != (payload.lng is None):
        raise ApiError(
            status_code=422, code="VALIDATION_ERROR",
            message="Hay que mandar latitud y longitud juntas.",
        )

    abierto = (
        await db.execute(
            text(
                """
                SELECT id, patient_id, checked_in_at
                FROM care_shifts
                WHERE caregiver_id = :uid AND checked_out_at IS NULL
                """
            ),
            {"uid": ctx.user.user_id},
        )
    ).mappings().first()

    if payload.type == "in":
        if abierto is not None:
            if str(abierto["patient_id"]) == ctx.patient_id:
                # Ya estaba en turno con este paciente. Se devuelve el turno
                # que ya existe en vez de abrir otro.
                return CheckinOut(
                    shift_status="checked_in",
                    shift_id=abierto["id"],
                    checked_in_at=abierto["checked_in_at"],
                    checked_out_at=None,
                    duration_seconds=None,
                )
            raise ApiError(
                status_code=409, code="SHIFT_ALREADY_OPEN",
                message="Tienes un turno abierto con otro paciente. "
                        "Marca la salida de ese turno antes de entrar a este.",
            )

        fila = (
            await db.execute(
                text(
                    """
                    INSERT INTO care_shifts (
                        patient_id, caregiver_id, checked_in_at,
                        in_latitude, in_longitude
                    ) VALUES (:pid, :uid, now(), :lat, :lng)
                    RETURNING id, checked_in_at, checked_out_at, duration_seconds
                    """
                ),
                {"pid": ctx.patient_id, "uid": ctx.user.user_id,
                 "lat": payload.lat, "lng": payload.lng},
            )
        ).mappings().first()
        await db.commit()
        return CheckinOut(
            shift_status="checked_in",
            shift_id=fila["id"],
            checked_in_at=fila["checked_in_at"],
            checked_out_at=fila["checked_out_at"],
            duration_seconds=fila["duration_seconds"],
        )

    # type == 'out'
    if abierto is None or str(abierto["patient_id"]) != ctx.patient_id:
        # No hay turno que cerrar con este paciente. Se informa el ultimo
        # turno cerrado, que es lo que la pantalla necesita para quedar
        # mostrando 'fuera de turno'.
        ultimo = (
            await db.execute(
                text(
                    """
                    SELECT id, checked_in_at, checked_out_at, duration_seconds
                    FROM care_shifts
                    WHERE caregiver_id = :uid AND patient_id = :pid
                    ORDER BY checked_in_at DESC
                    LIMIT 1
                    """
                ),
                {"uid": ctx.user.user_id, "pid": ctx.patient_id},
            )
        ).mappings().first()
        if ultimo is None:
            raise ApiError(
                status_code=409, code="NO_OPEN_SHIFT",
                message="No tienes un turno abierto con este paciente.",
            )
        return CheckinOut(
            shift_status="checked_out",
            shift_id=ultimo["id"],
            checked_in_at=ultimo["checked_in_at"],
            checked_out_at=ultimo["checked_out_at"],
            duration_seconds=ultimo["duration_seconds"],
        )

    fila = (
        await db.execute(
            text(
                """
                UPDATE care_shifts
                   SET checked_out_at = now(),
                       out_latitude  = :lat,
                       out_longitude = :lng,
                       updated_at = now()
                 WHERE id = :id AND checked_out_at IS NULL
                RETURNING id, checked_in_at, checked_out_at, duration_seconds
                """
            ),
            {"id": str(abierto["id"]), "lat": payload.lat, "lng": payload.lng},
        )
    ).mappings().first()
    await db.commit()

    return CheckinOut(
        shift_status="checked_out",
        shift_id=fila["id"],
        checked_in_at=fila["checked_in_at"],
        checked_out_at=fila["checked_out_at"],
        duration_seconds=fila["duration_seconds"],
    )
