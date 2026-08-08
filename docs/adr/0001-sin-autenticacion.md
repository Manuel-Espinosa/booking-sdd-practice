# Sin autenticación ni multiusuario

El sistema tiene un único actor (el Administrativo) y ninguna vista de login. Se consideró añadir un segundo rol (Paciente autoservicio) con cuentas de usuario, pero se descartó: la actividad pide un CRUD simple de 3 vistas, y añadir autenticación multiplicaría el alcance (login, permisos, registro de cuentas) sin aportar a los objetivos de aprendizaje de SDD. Cualquier persona con acceso a la app puede gestionar todas las Citas.
