# proyecto3_telegram_bot - Bot de Telegram para Negocios

Bot de Telegram para automatización básica de pequeños negocios con python-telegram-bot v21 y SQLite. Incluye FAQs interactivos, sistema de tickets, panel de admin y cierre automático de tickets.

![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)
![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen.svg)
![Last commit](https://img.shields.io/github/last-commit/javiersandovaltap-beep/proyecto3_telegram_bot.svg)

## DESCRIPCIÓN

Bot de Telegram diseñado para pequeños negocios que necesitan automatización básica sin complejidad excesiva. Permite a los clientes consultar preguntas frecuentes, abrir tickets de soporte y contactar al negocio, mientras que los administradores pueden gestionar tickets y cerrarlos manual o automáticamente.

Audiencia objetivo: pequeños negocios con 1-50 usuarios concurrentes que necesitan una solución simple para atención al cliente básica.

Características principales:

- Sistema interactivo de FAQs con navegación por botones
- Sistema de tickets de soporte con estados (abierto, cerrado, cerrado-auto)
- Panel de administrador para listar y cerrar tickets
- Cierre automático de tickets después de N días (configurable)
- Mensajes de bienvenida y ayuda
- Información de contacto configurable

## ESTADO DEL PROYECTO

Versión actual: v0.4-stable (Fase 4 completada)

Qué funciona:

- Todos los handlers implementados: /start, /help, /contacto, /faq, /ticket, /estado, /admin, /cerrar
- Sistema de tickets completado con base de datos SQLite
- Panel de admin funcional para usuarios autorizados
- Scheduler para cierre automático de tickets
- Pruebas unitarias completas: 69 tests (28 database + 13 start + 14 tickets + 14 admin)
- Cobertura del 100% en database.py
- Logging estructurado y manejador de errores global

Qué no funciona / Limitaciones conocidas:

- No hay despliegue en producción (solo para portfolio/local)
- No hay validación end-to-end con Telegram real (requiere token de BotFather)
- Las pruebas usan mocks, no conexión real a Telegram
- Diseñado para un solo negocio (no multi-tenant)
- Sin límite de tasa más allá de los límites integrados de Telegram
- Sin cache avanzado de FAQs (lee disco en cada llamada, adecuado para pocos FAQs)
- Tests de handlers aún sin medir cobertura (solo database.py tiene 100%)

Nota: Este es un proyecto de portafolio, no software listo para producción. Está diseñado para demostrar habilidades de ingeniería, no para manejar carga de producción real.

## STACK

- Python 3.9+ (probado en 3.14.5, cualquier versión >= 3.9 es aceptable)
- python-telegram-bot v21 - Framework oficial para la API de Telegram
- SQLite (stdlib sqlite3) - Persistencia ligera de usuarios y tickets
- python-dotenv - Carga de variables de entorno desde .env
- APScheduler - Programador de trabajos para cierre automático de tickets
- pytest + pytest-asyncio + pytest-cov - Framework de testing (solo para desarrollo)

## INSTALACIÓN

Prerrequisitos:

- Python 3.9+ instalado
- Git instalado

Pasos:

    # Clonar el repositorio
    git clone https://github.com/tu-usuario/proyecto3_telegram_bot.git
    cd proyecto3_telegram_bot

    # Crear entorno virtual
    python -m venv .venv

    # Activar entorno virtual (Git Bash en Windows)
    source .venv/Scripts/activate

    # Instalar dependencias de runtime
    pip install -r requirements.txt

    # Instalar dependencias de desarrollo (opcional, para pruebas)
    pip install -r requirements-dev.txt

    # Configurar variables de entorno
    cp .env.example .env
    # Editar .env y agregar:
    # BOT_TOKEN=tu_token_de_BotFather
    # ADMIN_IDS=tu_id_de_telegram,otro_id_admin
    # BUSINESS_NAME=Tu_Negocio
    # BUSINESS_CONTACT=contacto@tunegocio.com
    # TICKET_AUTO_CLOSE_DAYS=7 (valor por defecto, 0 para desactivar)

    # Ejecutar el bot
    python bot.py

## CONFIGURACIÓN

| Variable de entorno | Descripción | Ejemplo |
|---|---|---|
| BOT_TOKEN | Token del bot obtenido de @BotFather (requerido) | 123456789:ABCdefGHIjklMNOpqrSTUvwxYZ |
| ADMIN_IDS | IDs de Telegram de administradores (separados por coma) | 123456789,987654321 |
| BUSINESS_NAME | Nombre de tu negocio (por defecto: "Nuestro Negocio") | Mi Negocio |
| BUSINESS_CONTACT | Email o contacto de tu negocio (por defecto: "contacto@empresa.com") | contacto@minegocio.com |
| TICKET_AUTO_CLOSE_DAYS | Días antes de cerrar ticket automáticamente (por defecto: 7, 0 para desactivar) | 7 |

## USO

Cómo ejecutar:

    python bot.py

Comandos disponibles:

| Comando | Descripción |
|---|---|
| /start | Mensaje de bienvenida e introducción al bot |
| /help | Lista completa de comandos disponibles |
| /faq | Menú interactivo de preguntas frecuentes |
| /ticket \<mensaje\> | Crear nuevo ticket de soporte con el mensaje especificado |
| /estado | Ver el estado de tu último ticket |
| /contacto | Mostrar información de contacto del negocio |
| /admin | Panel de administrador (solo para usuarios en ADMIN_IDS) |
| /cerrar \<ticket_id\> | Cerrar un ticket específico (solo admins) |

## TESTING

Cómo ejecutar pruebas:

    # Ejecutar todas las pruebas
    pytest

    # Ejecutar pruebas con modo detallado
    pytest -v

    # Ejecutar pruebas con cobertura
    pytest --cov=database --cov=handlers

Estado actual de las pruebas:

- Total de tests: 69 (28 database + 13 start + 14 tickets + 14 admin)
- Cobertura de database.py: 100%
- Cobertura de handlers: no medida (pendiente para futura iteración)
- Estado: todas las pruebas pasan

## ESTRUCTURA DEL PROYECTO

    proyecto3_telegram_bot/
    ├── .gitignore              # Exclusiones de secrets y artifacts
    ├── SESSION_STATE.md        # Fuente de verdad del proyecto (leer primero)
    ├── CLAUDE.md               # Referencia operativa (cómo trabajar en el proyecto)
    ├── AGENTS.md               # Política de enrutamiento de 3 modelos
    ├── ALTERNATIVES.md         # Trade-offs de diseño y decisiones arquitectónicas
    ├── POSTMORTEM.md           # Análisis del experimento de 3 modelos
    ├── bot.py                  # Punto de entrada principal, registro de handlers
    ├── config.py               # Carga de variables de entorno y validación de BOT_TOKEN
    ├── database.py             # Capa de acceso a SQLite (usuarios, tickets)
    ├── scheduler.py            # Job APScheduler para cierre automático de tickets
    ├── requirements.txt        # Dependencias de runtime
    ├── requirements-dev.txt    # Dependencias de desarrollo (testing)
    ├── pytest.ini              # Configuración de pytest
    ├── .env.example            # Plantilla para variables de entorno
    ├── faqs.json               # Preguntas frecuentes configurables
    ├── handlers/
    │   ├── __init__.py
    │   ├── start.py            # Handlers /start, /help, /contacto
    │   ├── faq.py              # Handler /faq con validación de regex
    │   ├── tickets.py          # Handlers /ticket, /estado con escape de Markdown
    │   └── admin.py            # Handlers /admin, /cerrar (solo administradores)
    └── tests/
        ├── __init__.py
        ├── conftest.py         # Fixtures de pytest (tmp_db, initialized_db)
        ├── test_database.py    # 28 tests para capa de database (100% coverage)
        ├── test_start.py       # 13 tests para handlers/start.py
        ├── test_tickets.py     # 14 tests para handlers/tickets.py
        └── test_admin.py       # 14 tests para handlers/admin.py

## LIMITACIONES Y DECISIONES DE DISEÑO

Lo que este proyecto NO es:

- No es software listo para producción para 1000+ usuarios concurrentes
- No es una solución multi-tenant (diseñado para un solo negocio)
- No usa Docker ni despliegue en producción (solo ejecución local)
- No tiene cache avanzado ni pooling de conexiones
- No implementa webhooks (usa polling simple de Telegram)
- No tiene interfaz web aparte de Telegram

Decisiones de diseño intencionales (ver ALTERNATIVES.md para discusión completa):

- SQLite en lugar de PostgreSQL: simplicidad y cero configuración adecuada para pequeños negocios
- Polling en lugar de webhook: no se necesita servidor HTTPS ni certificado SSL
- Sin cache de FAQs: con solo 4-10 FAQs, el cache del sistema de archivos es suficiente
- Sin límite de tasa adicional: los límites integrados de Telegram (30 mensajes/segundo) son suficientes para pequeños negocios
- Single-tenant: simplifica el modelo de datos y backups (requiere múltiples instancias para múltiples negocios)

Diseñado para: 1-50 usuarios concurrentes, un solo negocio, una sola instancia.

## FLUJO DE TRABAJO Y APRENDIZAJE

Este proyecto siguió un enfoque de desarrollo en 5 fases con experimentación de 3 modelos para demostrar rigor de ingeniería:

1. Fase 0 - Recovery: configuración inicial del entorno y estructura básica
2. Fase 1 - Critical Blockers: resolución de 6 bugs críticos (validación de token, handlers faltantes, manejo de errores, escape de Markdown, logging)
3. Fase 2 - Workflow Discipline: creación de documentación de referencia (CLAUDE.md, AGENTS.md, ALTERNATIVES.md, SESSION_STATE.md)
4. Fase 3 - Stabilization: path absoluto de DB, cache de FAQs, parsing de ADMIN_IDS, scheduler con auto-cierre
5. Fase 4 - Hardening: refactor de connection manager, configuración de pytest, 69 tests con 100% coverage en database.py
6. Fase 5 - Reflection: post-mortem (ver POSTMORTEM.md), README final con badges, tag v1.0-stable

Experimento de 3 modelos: durante las fases 2 y 4, se utilizó un sistema de enrutamiento de 3 modelos para comparar capacidades:

- opus (Minimax M2.7): mejor para razonamiento complejo y pruebas técnicas
- sonnet (Nemotron): bueno para ediciones mecánicas pero propenso a alucinaciones en documentación de estado
- haiku (GLM-5.1): bueno para documentación con verificación cruzada pero menos preciso para mocking síncrono/asíncrono

Este enfoque demuestra proceso de ingeniería para revisores de portafolio: planificación, experimentación, documentación honesta y mejora iterativa. Ver POSTMORTEM.md para el análisis completo.

## LICENCIA

MIT License

Copyright (c) 2026 javiersandovaltap-beep

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
