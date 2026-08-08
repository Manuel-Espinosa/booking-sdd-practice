# Administración de Citas Constitution

## Core Principles

### I. Alcance Mínimo Viable

El sistema implementa exclusivamente el CRUD de Citas descrito en la especificación:
registrar, listar, ver detalle, editar y cancelar/eliminar. No se agregan pantallas,
roles, notificaciones, reportes, exportaciones ni integraciones que no estén pedidas
explícitamente. Ante cualquier duda sobre si una funcionalidad "sería útil", la
respuesta por defecto es no incluirla. El ADR-0001 (sin autenticación) es un ejemplo
vigente de este principio: se descartó un segundo actor y su infraestructura de login
porque no aportaba a los objetivos de aprendizaje de SDD ni al alcance pactado.
Cualquier ampliación de alcance requiere primero actualizar `spec.md` — nunca se
decide en el código.

### II. Spec-antes-que-código

Ninguna línea de código de producción se escribe sin que exista primero un requisito
funcional (RF), regla de negocio (RN) o criterio de aceptación (CA) trazable en
`specs/001-administracion-citas/spec.md`. Si durante la implementación surge una
necesidad no contemplada (un campo, una validación, una vista), el flujo correcto es:
1) detener la implementación, 2) actualizar la especificación con el nuevo
RF/RN/CA, 3) continuar. El código es una consecuencia de la especificación, no al
revés. Los commits del repositorio deben reflejar este orden: constitución →
especificación → plan → tareas → implementación.

### III. Toda Regla de Negocio Tiene Prueba Automática (NON-NEGOTIABLE)

Cada regla de negocio (RN) y cada criterio de aceptación (CA) definido en `spec.md`
debe tener al menos una prueba automatizada asociada, identificable por nombre (p.ej.
`test_ca02_rechaza_traslape_de_horario`). La regla de no-traslape de horarios, por ser
la lógica de negocio más sensible del sistema, requiere validación tanto a nivel de
formulario/modelo Django (`clean()`) como su propia prueba unitaria dedicada — no basta
con una constraint de base de datos. La matriz de trazabilidad
(`specs/001-administracion-citas/trazabilidad.md`) es el artefacto de verificación de
este principio y debe mantenerse actualizada: ningún RF/RN/CA puede quedar sin fila,
sin componente real y sin prueba real que lo cubra.

### IV. Reproducibilidad con Docker Compose (NON-NEGOTIABLE)

La aplicación completa debe quedar funcional ejecutando únicamente `docker compose up`
desde la raíz del proyecto, sin pasos manuales adicionales (sin correr migraciones a
mano, sin crear superusuario a mano, sin editar archivos de configuración después de
levantar el contenedor). Las migraciones de Django se aplican automáticamente en el
entrypoint del contenedor. Los datos persisten en un volumen Docker nombrado (no
efímero), de modo que reiniciar el contenedor no borra las Citas registradas. Cualquier
cambio de dependencias (`pyproject.toml`/`uv.lock`) debe reflejarse de inmediato en la
imagen Docker para que este principio no se rompa silenciosamente.

## Restricciones Técnicas

- Backend: Django (última versión estable), gestionado con `uv` (no `pip` global, no
  `venv` manual).
- Base de datos: SQLite en volumen Docker nombrado.
- UI: templates Django server-rendered + Bootstrap 5 vía CDN. Sin build tools de
  frontend (sin Node, sin bundlers).
- Testing: `pytest` + `pytest-django`.
- Un único actor humano (Administrativo), sin autenticación, según ADR-0001.

## Flujo de Trabajo SDD

El desarrollo sigue estrictamente el orden: constitución → especificación → plan
técnico → lista de tareas → implementación → pruebas → matriz de trazabilidad. Cada
fase se apoya en los artefactos de Spec Kit (`.specify/templates/`) y en el glosario de
dominio de `CONTEXT.md`. Los ADR en `docs/adr/` documentan decisiones de alcance que se
apartan de la solución obvia; toda decisión de ese tipo debe registrarse ahí antes de
implementarse.

## Governance

Esta constitución prevalece sobre cualquier preferencia de implementación individual.
Cualquier violación a los principios I–IV debe justificarse explícitamente en la
sección "Complexity Tracking" de `plan.md`; si no puede justificarse, la
funcionalidad se recorta en vez de romper el principio. Las enmiendas a esta
constitución requieren actualizar este archivo y registrar el motivo en el historial
de commits de git.

**Version**: 1.0.0 | **Ratified**: 2026-08-08 | **Last Amended**: 2026-08-08
