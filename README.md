# Marketing Analytics Dashboard

Sistema completo de métricas y embudo para ecommerce LATAM.

## Stack Tecnológico
- **Backend**: FastAPI
- **Frontend**: Streamlit
- **Database**: PostgreSQL + TimescaleDB
- **Cache**: Redis
- **ETL**: Airflow
- **Deployment**: Docker Compose

## Requisitos Previos
- Docker & Docker Compose
- Python 3.11+ (para desarrollo local)

## Configuración
1.  Clonar el repositorio.
2.  Crear un archivo `.env` basado en `.env.example` (si aplica) con las credenciales de las plataformas de anuncios.
3.  Asegurarse de que los puertos 8000, 8501, 5432, 6379 y 8080 estén libres.

## Despliegue Rápido
```bash
docker-compose up --build
```

## Acceso
- **Dashboard**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs
- **Airflow**: http://localhost:8080
- **Database**: localhost:5432

## Estructura del Proyecto
- `app/`: Código fuente de la aplicación (Backend + Dashboard + ETL)
- `airflow/`: DAGs de Airflow
- `sql/`: Scripts de inicialización de base de datos
- `config/`: Archivos de configuración JSON
