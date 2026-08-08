# Administración de Citas

**Materia:** Programación Avanzada — Parcial 3, Actividad 2
**Alumno:** Manuel Espinosa

## Descripción

CRUD web simple para que un Administrativo registre, consulte, actualice y cancele
Citas de pacientes en un consultorio, construido como práctica de **Spec-Driven
Development (SDD)** usando **GitHub Spec Kit**. No requiere autenticación (ver
`docs/adr/0001-sin-autenticacion.md`). La entidad central es la Cita, con Folio único
autogenerado, ciclo de vida de Estado (Pendiente → Confirmada → Atendida, y Cancelada)
y una regla de negocio de no-traslape de horarios validada a nivel de modelo Django.

Todo el proceso de diseño (constitución, especificación, plan técnico, tareas y
matriz de trazabilidad) vive en `specs/001-administracion-citas/` y en
`.specify/memory/constitution.md`.

## Tecnologías

- Python 3.13 + Django 6.1, gestionado con `uv` (`pyproject.toml` / `uv.lock`)
- SQLite (volumen Docker nombrado para persistencia)
- Templates Django server-rendered + Bootstrap 5 vía CDN (sin build tools de frontend)
- `pytest` + `pytest-django` (23 pruebas, ver `tests/`)
- Docker + Docker Compose para arranque reproducible

## Estructura relevante

```
booking-sdd-practice/
├── CONTEXT.md                          # Glosario de dominio
├── docs/adr/0001-sin-autenticacion.md  # ADR de alcance
├── .specify/memory/constitution.md     # Constitución del proyecto (4 principios)
├── specs/001-administracion-citas/
│   ├── spec.md            # Especificación funcional (RF, RN, CA)
│   ├── plan.md             # Plan técnico
│   ├── tasks.md            # Lista de tareas
│   └── trazabilidad.md     # Matriz RF/RN/CA -> componente -> prueba
├── citas/                  # App Django (modelo, formulario, vistas, templates)
├── config/                 # Proyecto Django (settings, urls raíz)
├── tests/                  # Pruebas pytest-django (IDs de CA en el nombre)
├── Dockerfile / docker-compose.yml / docker/entrypoint.sh
└── pytest.ini
```

## Instrucciones de ejecución

### Opción A — Docker Compose (recomendada, sin pasos manuales)

```bash
docker compose up -d
```

Deja la app corriendo en `http://localhost:8000/` con migraciones aplicadas
automáticamente (`docker/entrypoint.sh`). Los datos persisten en el volumen nombrado
`sqlite_data` aunque el contenedor se reinicie.

Vistas:
- Lista de Citas: `http://localhost:8000/`
- Nueva Cita: `http://localhost:8000/nueva/`
- Detalle de una Cita: `http://localhost:8000/<folio>/` (p.ej. `http://localhost:8000/C-000001/`)

### Opción B — Local con uv

```bash
uv sync
uv run manage.py migrate
uv run manage.py runserver
```

### Pruebas

```bash
uv run pytest -v
```

23 pruebas, todas trazables a un RF/RN/CA de `specs/001-administracion-citas/spec.md`
(ver matriz en `specs/001-administracion-citas/trazabilidad.md`).
