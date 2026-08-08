# Implementation Plan: Administración de Citas

**Branch**: `001-administracion-citas` | **Date**: 2026-08-08 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-administracion-citas/spec.md`

## Summary

CRUD web de 3 vistas sobre la entidad Cita (lista, formulario crear/editar, detalle),
con Folio autogenerado, ciclo de vida de Estado controlado y validación de no-traslape
de horarios a nivel de modelo Django. Sin autenticación (ADR-0001). Empaquetado con
Docker Compose para arranque reproducible con un solo comando.

## Technical Context

**Language/Version**: Python 3.14 (sistema), gestionado con `uv`.

**Primary Dependencies**: Django (última estable vía `uv add django`), sin DRF (no se
pidió API — el CRUD es server-rendered). Bootstrap 5 vía CDN para estilos, sin build
tools de frontend.

**Storage**: SQLite, archivo `db.sqlite3` dentro de un volumen Docker nombrado
(`sqlite_data`), para persistencia entre reinicios del contenedor.

**Testing**: `pytest` + `pytest-django`, ejecutado con `uv run pytest`.

**Target Platform**: Contenedor Docker Linux (`web`), expuesto en el puerto 8000.

**Project Type**: Web application (single Django project, sin frontend separado).

**Performance Goals**: No aplica un objetivo de rendimiento específico — uso de
consultorio con bajo volumen de Citas; se prioriza correctitud de las reglas de
negocio sobre throughput.

**Constraints**: `docker compose up` debe dejar la app funcional sin pasos manuales
(migraciones automáticas en el entrypoint); no se usa autenticación (ADR-0001); no se
implementa nada fuera de lo listado en `spec.md` (Principio I de la constitución).

**Scale/Scope**: 3 vistas, 1 entidad (Cita), 1 actor, sin roles ni multiusuario.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Chequeo | Resultado |
|---|---|---|
| I. Alcance mínimo viable | ¿El plan agrega algo no pedido en spec.md (login, roles, API REST, notificaciones)? | PASS — solo las 3 vistas CRUD y las reglas descritas |
| II. Spec-antes-que-código | ¿Cada componente de este plan traza a un FR/RN/CA de spec.md? | PASS — ver sección "Trazabilidad" abajo y `trazabilidad.md` final |
| III. Prueba automática por regla de negocio | ¿El plan reserva tiempo/tareas para tests de RN-001, RN-002, RN-003? | PASS — ver Phase de testing en `tasks.md` |
| IV. Reproducibilidad con Docker Compose | ¿El plan incluye Dockerfile + compose + entrypoint con migraciones automáticas? | PASS — ver sección "Dockerización" abajo |

No hay violaciones que requieran justificación en Complexity Tracking.

## Project Structure

### Documentation (this feature)

```text
specs/001-administracion-citas/
├── spec.md              # Especificación funcional
├── plan.md              # Este archivo
├── tasks.md             # Lista de tareas de implementación
└── trazabilidad.md       # Matriz RF/RN/CA -> componente -> prueba
```

### Source Code (repository root)

```text
booking-sdd-practice/
├── pyproject.toml             # Gestionado por uv (uv init / uv add django)
├── uv.lock
├── manage.py
├── config/                    # Proyecto Django (settings, urls raíz, wsgi/asgi)
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── citas/                     # App Django del dominio Cita
│   ├── __init__.py
│   ├── models.py               # Modelo Cita, choices de Estado, clean() de RN-001/RN-002
│   ├── forms.py                 # CitaForm (create/update, reutilizado)
│   ├── views.py                  # ListView, DetailView, Create/UpdateView, delete, transiciones de estado
│   ├── urls.py
│   ├── admin.py
│   ├── migrations/
│   └── templates/citas/
│       ├── base.html            # Layout Bootstrap 5 (CDN)
│       ├── cita_list.html       # Vista 1: lista
│       ├── cita_form.html       # Vista 2: crear/editar
│       └── cita_detail.html     # Vista 3: detalle
├── tests/
│   ├── conftest.py
│   ├── test_models.py           # RN-001, RN-002, RN-003 a nivel modelo
│   ├── test_views_list.py       # CA-08
│   ├── test_views_create.py     # CA-01, CA-02, CA-03
│   ├── test_views_update.py     # CA-09, CA-10
│   ├── test_views_detail.py     # FR-005, edge case 404
│   └── test_views_estado.py     # CA-04 a CA-07, CA-11
├── docker/
│   └── entrypoint.sh            # migrate automático + runserver
├── Dockerfile
├── docker-compose.yml
├── pytest.ini                   # DJANGO_SETTINGS_MODULE para pytest-django
├── .gitignore
└── CONTEXT.md / docs/adr/       # Ya existentes, sin tocar
```

**Structure Decision**: Proyecto Django único (`config/`) con una sola app de dominio
(`citas/`). No se separa backend/frontend porque no hay frontend independiente — los
templates Django ya sirven HTML con Bootstrap 5 vía CDN. Los tests viven en `tests/` a
nivel de repo (no dentro de la app) para mantener `citas/` enfocada en el código de
producción, y usan `pytest-django` con `DJANGO_SETTINGS_MODULE=config.settings`.

## Decisiones de arquitectura

1. **Folio autogenerado**: se implementa como `CharField` único con valor por defecto
   calculado en `save()` (formato `C-000001`, secuencial por conteo), no como PK
   visible, para separar identidad interna (`id`) de identificador de negocio
   (`folio`), conforme a CONTEXT.md ("Folio: identificador único... permite consultar
   una Cita posteriormente").
2. **Validación de traslape (RN-001)**: implementada en `Cita.clean()` — consulta
   `Cita.objects.exclude(pk=self.pk).filter(fecha_hora=self.fecha_hora).exclude(estado=Cita.Estado.CANCELADA).exists()`
   y lanza `ValidationError` si es `True`. El `ModelForm` llama `full_clean()` por
   defecto en `is_valid()`, así que el mensaje llega al template sin código adicional
   en la vista. Esto cumple explícitamente el requisito de "validarse a nivel de
   formulario/modelo Django, no solo constraint de BD".
3. **Ciclo de vida de Estado (RN-002)**: se modela con `TextChoices` y un método
   `Cita.transiciones_validas()` que documenta el grafo Pendiente→{Confirmada,
   Cancelada}, Confirmada→{Atendida, Cancelada}, Atendida→{}. Las vistas de cambio de
   estado (confirmar/atender/cancelar) validan la transición antes de guardar y
   devuelven error si no es válida.
4. **Formulario único crear/editar**: una sola `CitaForm` (ModelForm) y un solo
   template `cita_form.html`, usados tanto por la vista de creación como por la de
   edición (Django `CreateView`/`UpdateView` comparten template por convención de
   nombre `citas/cita_form.html`).
5. **Dockerización**: `Dockerfile` basado en imagen `python:3.13-slim` (o la que uv
   soporte) que instala `uv`, copia el proyecto y usa `uv sync --frozen`. El
   `docker-compose.yml` define un único servicio `web`, monta el volumen nombrado
   `sqlite_data` en la ruta donde vive `db.sqlite3`, expone `8000:8000`, y su comando
   apunta a `docker/entrypoint.sh`, que corre `uv run manage.py migrate --noinput` y
   luego `uv run manage.py runserver 0.0.0.0:8000`.

## Complexity Tracking

No aplica — no hay violaciones a la constitución que requieran justificación.
