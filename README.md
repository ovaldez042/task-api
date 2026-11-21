Task API

API REST para la gestión de tareas, desarrollada con Python, Django y Django REST Framework.

El proyecto permite administrar tareas mediante operaciones CRUD, aplicar filtros por estado y responsable, y consultar los resultados mediante paginación.

Características

- Crear tareas.
- Consultar todas las tareas o una tarea específica.
- Actualizar tareas completa o parcialmente.
- Eliminar tareas.
- Filtrar por estado.
- Buscar por responsable.
- Combinar filtros en una misma consulta.
- Paginación configurable.
- Validación de datos de entrada.
- Respuestas HTTP adecuadas.
- Pruebas automatizadas.

Tecnologías utilizadas

Tecnología| Versión
Python| 3.13
Django| 5.2.19
Django REST Framework| 3.18.3
SQLite| Incluido con Python
Git| Control de versiones

Requisitos

- Python 3.10 o superior.
- pip.
- Git.

Instalación y ejecución

1. Clonar el repositorio

git clone https://github.com/ovaldez042/task-api.git
cd task-api

2. Crear un entorno virtual

python -m venv .venv

Activarlo:

source .venv/bin/activate

3. Instalar las dependencias

pip install -r requirements.txt

4. Aplicar las migraciones

python manage.py migrate

5. Iniciar el servidor

python manage.py runserver

La API estará disponible en:

http://127.0.0.1:8000/api/tasks/

Endpoints disponibles

Método| Endpoint| Descripción
GET| "/api/tasks/"| Listar tareas
POST| "/api/tasks/"| Crear una tarea
GET| "/api/tasks/{id}/"| Consultar una tarea
PUT| "/api/tasks/{id}/"| Actualizar una tarea completa
PATCH| "/api/tasks/{id}/"| Actualizar parcialmente
DELETE| "/api/tasks/{id}/"| Eliminar una tarea

Estructura de una tarea

Ejemplo de solicitud para crear una tarea:

{
  "title": "Preparar documentación",
  "description": "Completar la documentación del proyecto",
  "status": "pending",
  "responsible": "Juan",
  "due_date": "2026-12-15"
}

Campos

Campo| Tipo| Descripción
"id"| Integer| Identificador generado automáticamente
"title"| String| Título de la tarea
"description"| String| Descripción opcional
"status"| String| Estado de la tarea
"responsible"| String| Persona responsable
"due_date"| Date| Fecha límite en formato "YYYY-MM-DD"

El título, el responsable y la fecha límite son obligatorios. La descripción puede estar vacía.

Estados disponibles

Valor| Descripción
"pending"| Pendiente
"in_progress"| En curso
"done"| Hecha

Filtros

La API permite filtrar las tareas mediante parámetros en la URL.

Filtrar por estado

GET /api/tasks/?status=pending

Filtrar por responsable

GET /api/tasks/?responsible=Juan

Combinar filtros

GET /api/tasks/?status=in_progress&responsible=Juan

La búsqueda por responsable admite coincidencias parciales y no distingue entre mayúsculas y minúsculas.

Los estados no válidos producen una respuesta HTTP 400.

Paginación

La API utiliza paginación por número de página.

- Tamaño predeterminado: 10 tareas.
- Tamaño máximo: 50 tareas por página.

Ejemplo:

GET /api/tasks/?page=1&page_size=5

La respuesta incluye los resultados y los enlaces a la página siguiente y anterior cuando corresponda.

Códigos de respuesta HTTP

Código| Significado
"200 OK"| Consulta o actualización correcta
"201 Created"| Tarea creada correctamente
"204 No Content"| Tarea eliminada correctamente
"400 Bad Request"| Datos o filtros inválidos
"404 Not Found"| Recurso inexistente

Pruebas automatizadas

Para ejecutar las pruebas:

python manage.py test

La suite actual incluye ocho pruebas que verifican:

- Creación de tareas.
- Listado de tareas.
- Aplicación de filtros.
- Actualización de tareas.
- Rechazo de datos inválidos.
- Eliminación de tareas.
- Funcionamiento de la paginación.
- Rechazo de filtros con estados no válidos.

Estructura del proyecto

task-api/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── tasks/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   └── admin.py
│
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md

Decisiones técnicas

- Django REST Framework: se utilizó para construir la API y gestionar la serialización y validación de datos.
- ModelViewSet: permite centralizar las operaciones CRUD y mantener las vistas concisas.
- SQLite: se eligió para facilitar la instalación y ejecución local sin depender de un servidor externo.
- PageNumberPagination: permite controlar el tamaño de las respuestas y limitar el número máximo de resultados.
- Filtros en el queryset: permiten combinar criterios de búsqueda y mantener las consultas organizadas.
- Campo de texto para el responsable: se utiliza porque el alcance actual no requiere autenticación ni administración de usuarios.

Mejoras futuras

- Incorporar autenticación y permisos.
- Asociar responsables a usuarios registrados.
- Añadir documentación interactiva mediante OpenAPI.
- Incorporar PostgreSQL para entornos de producción.
- Ampliar la cobertura de pruebas.
- Configurar integración continua.

Uso de inteligencia artificial

Se utilizó ChatGPT como herramienta de apoyo durante el desarrollo para analizar los requisitos, orientar la estructura del proyecto, revisar implementaciones y resolver errores.

Las propuestas se fueron aplicando y verificando en el entorno local. Se realizaron pruebas manuales de los endpoints y se ejecutaron las pruebas automatizadas para comprobar el funcionamiento de la API.

Licencia

Proyecto desarrollado con fines de evaluación técnica.
