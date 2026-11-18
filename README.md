# DeporteSevilla AI

Proyecto educativo multiagente para consultas sobre deporte municipal de Sevilla.

## Estado
Sprint 1: especificación y estructura inicial. El RAG, las herramientas y el grafo todavía no están implementados.

## Arquitectura prevista
CLI / Streamlit → contrato de aplicación → LangGraph (supervisor, documental, instalaciones, sintetizar, aplicar) → herramientas controladas. Interrupción humana antes de aplicar.

## Fuentes candidatas
- https://imd.sevilla.org/
- https://www.juntadeandalucia.es/datosabiertos/portal/dataset/censo-de-instalaciones-deportivas

Antes de indexar, verificar disponibilidad, permisos, fecha y vigencia de cada fuente.

## Desarrollo
Python 3.10+. Crear entorno virtual e instalar dependencias cuando se implementen los módulos. No subir secretos ni el índice vectorial.

## Git
Usar `main` estable, `develop` para integración y ramas `feature/*` con pull requests revisadas.
