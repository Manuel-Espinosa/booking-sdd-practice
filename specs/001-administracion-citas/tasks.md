# Tasks: Administración de Citas

**Input**: Design documents from `specs/001-administracion-citas/` (spec.md, plan.md)

**Tests**: Solicitados explícitamente (pytest-django, con IDs de CA en el nombre) —
se incluyen como tareas obligatorias, no opcionales.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: puede ejecutarse en paralelo (archivos distintos, sin dependencias)
- **[Story]**: a qué user story de spec.md pertenece (US1, US2, US3) o `-` si es
  infraestructura compartida

---

## Phase 1: Setup

- [x] T001 Inicializar proyecto Python con `uv init` en la raíz del repo
      (`pyproject.toml`, `uv.lock`).
- [x] T002 `uv add django pytest pytest-django` — agregar dependencias.
- [x] T003 `uv run django-admin startproject config .` — crear el proyecto Django
      (`config/settings.py`, `config/urls.py`).
- [x] T004 `uv run manage.py startapp citas` — crear la app de dominio.
- [x] T005 [P] Registrar `citas` en `INSTALLED_APPS` de `config/settings.py` y
      configurar `TIME_ZONE`/`USE_TZ` acorde a `fecha_hora`.
- [x] T006 [P] Crear `.gitignore` (Python/Django/uv: `.venv/`, `__pycache__/`,
      `*.pyc`, `db.sqlite3`, `.env`, `.claude/` credenciales).

**Checkpoint**: Proyecto Django arranca con `uv run manage.py runserver` sin errores.

---

## Phase 2: Foundational — Modelo Cita (bloqueante para todas las user stories)

- [x] T007 [-] Definir `Cita.Estado` (`TextChoices`: PENDIENTE, CONFIRMADA, ATENDIDA,
      CANCELADA) en `citas/models.py`. (RN-002)
- [x] T008 [-] Definir modelo `Cita` en `citas/models.py` con campos: `folio`
      (`CharField`, único, autogenerado en `save()`), `paciente`, `telefono`,
      `fecha_hora` (`DateTimeField`), `motivo`, `estado` (default PENDIENTE),
      `notas` (`blank=True`). (FR-001, FR-002, FR-003, RN-003)
- [x] T009 [-] Implementar `Cita.clean()` con la validación de no-traslape (RN-001):
      rechaza si existe otra Cita con `estado != CANCELADA` en la misma
      `fecha_hora`, excluyendo el propio `pk`. Mensaje de error claro en español.
- [x] T010 [-] Implementar `Cita.transiciones_validas()` / método
      `puede_transicionar_a(nuevo_estado)` que codifica el grafo de RN-002.
- [x] T011 [-] `uv run manage.py makemigrations citas` + revisar migración generada.
- [x] T012 [P] [-] Registrar `Cita` en `citas/admin.py` (utilidad de depuración, no es
      una de las 3 vistas requeridas).

**Checkpoint**: `uv run manage.py migrate` corre sin errores; el modelo es importable
y `Cita().clean()` lanza `ValidationError` en traslape.

---

## Phase 3: User Story 1 — Registrar una nueva Cita (Priority: P1) 🎯 MVP

**Goal**: El Administrativo puede crear una Cita con Folio y Estado Pendiente
automáticos, y el sistema rechaza traslapes.

**Independent Test**: Llenar el formulario de creación con datos válidos y verificar
Folio + Estado Pendiente en la lista.

### Tests for User Story 1

- [x] T013 [P] [US1] `tests/test_models.py::test_ca01_...` — crear Cita válida asigna
      folio único y estado Pendiente.
- [x] T014 [P] [US1] `tests/test_models.py::test_ca02_...` — crear segunda Cita en
      misma fecha_hora que una activa lanza `ValidationError`.
- [x] T015 [P] [US1] `tests/test_models.py::test_ca03_...` — crear Cita en fecha_hora
      de una Cita Cancelada existente SÍ se permite.
- [x] T016 [P] [US1] `tests/test_views_create.py` — vista de creación: GET 200, POST
      válido redirige y persiste, POST con traslape re-renderiza con error (CA-01,
      CA-02).

### Implementation for User Story 1

- [x] T017 [US1] `citas/forms.py::CitaForm` (ModelForm sobre `Cita`, campos
      editables, widgets Bootstrap).
- [x] T018 [US1] `citas/views.py::CitaCreateView` (CreateView, template
      `citas/cita_form.html`, redirige a detalle tras crear).
- [x] T019 [US1] `citas/templates/citas/base.html` (layout Bootstrap 5 vía CDN).
- [x] T020 [US1] `citas/templates/citas/cita_form.html` (formulario, muestra errores
      de `clean()`).
- [x] T021 [US1] `citas/urls.py` + include en `config/urls.py`: ruta `citas/nueva/`.

**Checkpoint**: User Story 1 funcional de forma independiente (crear Cita desde cero
funciona end-to-end).

---

## Phase 4: User Story 2 — Consultar y avanzar el estado de una Cita (Priority: P2)

**Goal**: Lista de Citas + detalle + transiciones de Estado (confirmar/atender/
cancelar) respetando RN-002.

**Independent Test**: Abrir detalle de una Cita Pendiente, confirmarla, verificar
Estado Confirmada en detalle y lista.

### Tests for User Story 2

- [x] T022 [P] [US2] `tests/test_views_list.py::test_ca08_...` — lista muestra folio,
      paciente, fecha_hora, estado de todas las Citas.
- [x] T023 [P] [US2] `tests/test_views_estado.py::test_ca04_...` — Pendiente →
      Confirmada.
- [x] T024 [P] [US2] `tests/test_views_estado.py::test_ca05_...` — Confirmada →
      Atendida.
- [x] T025 [P] [US2] `tests/test_views_estado.py::test_ca06_...` — Pendiente/
      Confirmada → Cancelada.
- [x] T026 [P] [US2] `tests/test_views_estado.py::test_ca07_...` — Atendida →
      Cancelada se rechaza.
- [x] T027 [P] [US2] `tests/test_views_detail.py` — detalle 200 con datos completos;
      folio inexistente devuelve 404.

### Implementation for User Story 2

- [x] T028 [US2] `citas/views.py::CitaListView` (ListView, template
      `citas/cita_list.html`).
- [x] T029 [US2] `citas/views.py::CitaDetailView` (DetailView por `folio`, template
      `citas/cita_detail.html`).
- [x] T030 [US2] `citas/views.py` — vistas de transición (`cita_confirmar`,
      `cita_atender`, `cita_cancelar`) que validan `puede_transicionar_a` (T010) y
      redirigen al detalle con mensaje de éxito/error.
- [x] T031 [US2] `citas/templates/citas/cita_list.html` (tabla Bootstrap con acciones
      ver/eliminar).
- [x] T032 [US2] `citas/templates/citas/cita_detail.html` (todos los campos + botones
      editar/confirmar/atender/cancelar/eliminar según Estado).
- [x] T033 [US2] Rutas en `citas/urls.py` para lista (`/`), detalle
      (`citas/<folio>/`) y transiciones.

**Checkpoint**: User Stories 1 y 2 funcionan juntas de forma independiente.

---

## Phase 5: User Story 3 — Editar o eliminar una Cita existente (Priority: P3)

**Goal**: Reutilizar el formulario para editar, y permitir eliminar una Cita.

**Independent Test**: Editar la fecha_hora de una Cita existente a un horario libre;
eliminar una Cita y verificar que desaparece de la lista.

### Tests for User Story 3

- [x] T034 [P] [US3] `tests/test_views_update.py::test_ca09_...` — edición válida
      persiste cambios.
- [x] T035 [P] [US3] `tests/test_views_update.py::test_ca10_...` — edición con
      traslape se rechaza igual que en creación.
- [x] T036 [P] [US3] `tests/test_views_update.py::test_edita_sin_cambiar_fecha` —
      editar sin cambiar `fecha_hora` no se autorrechaza (edge case).
- [x] T037 [P] [US3] `tests/test_views_estado.py::test_ca11_...` — eliminar Cita la
      quita de la lista.

### Implementation for User Story 3

- [x] T038 [US3] `citas/views.py::CitaUpdateView` (UpdateView, reutiliza
      `citas/cita_form.html` y `CitaForm` de T017).
- [x] T039 [US3] `citas/views.py::CitaDeleteView` (DeleteView, confirma y redirige a
      lista).
- [x] T040 [US3] Rutas de edición (`citas/<folio>/editar/`) y borrado
      (`citas/<folio>/eliminar/`) en `citas/urls.py`.
- [x] T041 [US3] Enlaces "Editar" y "Eliminar" en `cita_list.html` y
      `cita_detail.html`.

**Checkpoint**: Las 3 user stories funcionan juntas — CRUD completo.

---

## Phase 6: Dockerización (Principio IV de la constitución)

- [x] T042 [-] `docker/entrypoint.sh` — `uv run manage.py migrate --noinput` seguido
      de `uv run manage.py runserver 0.0.0.0:8000`.
- [x] T043 [-] `Dockerfile` — imagen Python + `uv`, copia proyecto, `uv sync
      --frozen`, `ENTRYPOINT ["docker/entrypoint.sh"]`.
- [x] T044 [-] `docker-compose.yml` — servicio `web`, build del Dockerfile, puerto
      `8000:8000`, volumen nombrado `sqlite_data` para la ruta de `db.sqlite3`.
- [x] T045 [-] Verificar `docker compose up -d` deja la app corriendo y las 3 vistas
      responden 200 (`curl`).

---

## Phase 7: Polish & Trazabilidad

- [x] T046 [P] [-] `README.md` (raíz de la tarea) con descripción, tecnologías e
      instrucciones de ejecución (local con `uv` y con Docker Compose).
- [x] T047 [-] `specs/001-administracion-citas/trazabilidad.md` — matriz RF/RN/CA →
      componente → prueba → estado.
- [x] T048 [-] Ejecutar `uv run pytest -v` y confirmar que TODAS las pruebas pasan.

---

## Dependencies & Execution Order

- Setup (Phase 1) → Foundational (Phase 2, modelo Cita) → User Stories (Phase 3, 4, 5
  en orden P1 → P2 → P3, aunque US2/US3 solo requieren el modelo de Phase 2, no entre
  sí) → Dockerización (Phase 6) → Polish/Trazabilidad (Phase 7).
- Dentro de cada user story: tests se escriben antes que la implementación
  correspondiente (rojo → verde), conforme a la skill TDD usada durante la
  construcción.

## Notes

- Commits sugeridos por fase, en orden: constitución → spec → plan → tasks → modelo/
  migraciones (Phase 2) → vistas/templates (Phases 3–5) → dockerización (Phase 6) →
  tests (si no fueron ya incluidos por fase) → trazabilidad (Phase 7).
- Cada [P] indica archivos distintos sin dependencia directa entre sí.
