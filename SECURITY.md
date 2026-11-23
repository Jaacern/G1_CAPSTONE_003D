# Política de seguridad — AgeCare

AgeCare es un proyecto académico (Capstone APT122, Duoc UC) que maneja, en su
diseño, datos de salud de adultos mayores. Este archivo explica qué versión se
mantiene, cómo reportar una vulnerabilidad y dónde está el detalle de los
controles aplicados.

## Versiones con soporte

| Rama | Uso | Soporte de seguridad |
| ---- | --- | :------------------: |
| `main` | Código y evidencias de la entrega final | ✅ |
| `deploy-azure` | Despliegue de demostración en Azure (VM con docker compose) | ✅ |
| Otras ramas | Trabajo en curso | ❌ |

## Cómo reportar una vulnerabilidad

No abras un *issue* público con el detalle. Escribe al Tech Lead del equipo,
Javier Cerna (perfil de GitHub `Jaacern`), indicando:

- qué componente está afectado (API, aplicación, reloj, infraestructura);
- cómo reproducirlo, con la versión o el commit;
- qué impacto tiene (qué dato o acción queda expuesta, y a quién).

El equipo confirma la recepción dentro de 3 días hábiles. Si el hallazgo se
confirma, se corrige en una rama propia con su prueba de regresión y se
registra en la tabla de hallazgos del README del código.

## Datos que nunca están en el repositorio

- Archivos `.env`, credenciales de proveedores (IA, correo, Firebase, Azure).
- Datos reales de pacientes. Las semillas de `backend/sql` son ficticias.

Las cuentas de demostración de las semillas usan una clave pública. En
producción quedan bloqueadas con `AGECARE_ENV=production` hasta que se les
cambie la clave (hallazgo F9).

## Detalle de los controles

Ver la sección **Seguridad** de
`Fase 2/Evidencias Proyecto/Evidencias de sistema/README.md`: autenticación,
autorización por paciente, rate limiting, registro de accesos, auditoría
ofensiva (hallazgos F1 a F17) y configuración de producción.
