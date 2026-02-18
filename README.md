# EduOdoo - Sistema Integral de Gestión para Academia de Inglés

## Descripción

EduOdoo es un módulo completo para la gestión de academias de idiomas. Permite administrar cursos de inglés (niveles A1-C2), sesiones, alumnos, profesores, matrículas y facturación.

## Características

### Modelos

- **Curso**: Cursos de inglés por niveles (A1 Principiante hasta C2 Maestría), con descripción, nivel y precio
- **Sesión**: Clases programadas con fecha, duración, control de ocupación en tiempo real
- **Alumno**: Datos personales completos (nombre, email, DNI, teléfono, fecha de nacimiento)
- **Profesor**: Profesores especializados por niveles con titulación y áreas de especialidad
- **Clase**: Horarios y grupos con días y horas definidos
- **Matrícula**: Gestión de inscripciones con flujo de estados y control de descuentos
- **Facturación**: Numeración automática de facturas (FACT-YYYY-XXXXX), control de pagos

### Datos Demo Incluidos

**4 Profesores:**
- Javier Martín Rivero → Niveles A1 y A2
- Juan Carlos Jiménez → Nivel B1
- Sergio Montes → Nivel B2
- Inés Romero → Niveles C1 y C2

**6 Cursos de Inglés:**
- Inglés A1 - Principiante (200€)
- Inglés A2 - Elemental (220€)
- Inglés B1 - Intermedio (280€)
- Inglés B2 - Intermedio Alto (320€)
- Inglés C1 - Avanzado (380€)
- Inglés C2 - Maestría (450€)

**20 Alumnos** distribuidos en los diferentes niveles con matrículas confirmadas

**14 Sesiones** programadas los martes y jueves en diferentes horarios (10:00 - 19:30)

### Relaciones ORM

- **Many2one**: Sesión → Curso, Sesión → Profesor, Matrícula → Alumno, etc.
- **Many2many**: Curso ↔ Profesor, Sesión ↔ Alumno
- **One2many**: Curso → Sesiones, Alumno → Matrículas
- **One2One (simulado)**: Matrícula → Factura

### Campos Computados (@api.depends)

- Porcentaje de ocupación de sesiones (asientos ocupados vs totales)
- Color dinámico según ocupación (verde, amarillo, naranja, rojo)
- Nombre completo de personas
- Totales calculados (sesiones, alumnos, etc.)

### Flujo de Estados

**Matrícula**: Borrador → Confirmada → Pagada (o Cancelada)
**Sesión**: Borrador → Confirmada → En Curso → Finalizada

### Validaciones (@api.constrains)

- No permitir que un profesor dé dos sesiones a la misma hora
- Asegurar que el número de alumnos no supere la capacidad de asientos
- Descuentos entre 0 y 100%
- Validación de DNI y email únicos

### Vistas Avanzadas

- **Calendario**: Para ver las sesiones programadas por día/semana/mes con colores por ocupación
- **Kanban**: Para gestión visual de sesiones, matrículas y progreso de cursos
- **List**: Listados con decoradores de color según estado y ocupación
- **Form**: Formularios completos con notebooks, chatter y flujo de estados
- **Search**: Filtros avanzados por nivel, estado, profesor, fechas

## Instalación

1. Copiar el módulo `eduodoo` en la carpeta de addons
2. Reiniciar el servidor Odoo con el parámetro `-u eduodoo`
3. El módulo cargará automáticamente los datos demo (profesores, cursos, alumnos, sesiones)

## Uso

### Flujo de Trabajo Típico

1. **Consultar datos demo**: El módulo incluye 4 profesores, 6 cursos, 20 alumnos y sesiones programadas
2. **Gestionar Profesores**: Editar o añadir profesores con sus especialidades por nivel
3. **Gestionar Cursos**: Los cursos de A1 a C2 ya están creados, se pueden modificar precios o descripciones
4. **Programar Sesiones**: Crear nuevas sesiones asignando curso, profesor, fecha y capacidad
5. **Registrar Alumnos**: Añadir nuevos estudiantes con sus datos personales
6. **Crear Matrículas**: Inscribir alumnos en cursos con posibilidad de descuentos
7. **Gestionar Facturas**: Al confirmar pago de matrícula, se genera automáticamente la factura

### Menús Principales

- **Gestión Académica**: Cursos, Clases, Sesiones, Calendario, Planificación
- **Personas**: Alumnos, Profesores
- **Administración**: Matrículas, Gestión Matrículas, Facturación

## Tecnología

### ORM y Lógica de Negocio

- Uso avanzado del ORM de Odoo 19.0
- Decoradores: `@api.depends`, `@api.constrains`, `@api.onchange`
- Herencia de mixins: `mail.thread`, `mail.activity.mixin`
- Secuencias automáticas para numeración de facturas

## Dependencias

- `base`: Módulo base de Odoo
- `mail`: Para funcionalidad de chatter, actividades y seguimiento

## Versión

- **Odoo**: 19.0
- **Módulo**: 1.0.0
- **Categoría**: Education

## Autor

EduOdoo Team

## Licencia

LGPL-3

---

## Screenshots

### Vista de Calendario de Sesiones
Visualización de todas las sesiones programadas con código de colores según ocupación.

### Vista Kanban de Cursos
Gestión visual de los 6 niveles de inglés con estadísticas de sesiones y alumnos.

### Vista de Matrícula con Flujo de Estados
Control del proceso de inscripción desde borrador hasta pago confirmado con generación automática de factura.

## Soporte

Para dudas o mejoras, contactar con el equipo de desarrollo.
