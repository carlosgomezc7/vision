> 📱 **Lectura móvil en GitHub:** También puedes abrir la versión en PDF dentro de [`docs/PLAN_MAESTRO_CTI_SOLUCIONES.pdf`](./docs/PLAN_MAESTRO_CTI_SOLUCIONES.pdf) o el Markdown en [`docs/PLAN_MAESTRO_CTI_SOLUCIONES.md`](./docs/PLAN_MAESTRO_CTI_SOLUCIONES.md).

# Plan Maestro Unificado: Auditoría Técnica de VISION + Arquitectura Comercial y Cloud en `ctisoluciones.dev` (100 % Astro)

## Goal Description

Transformar el repositorio `vision` en **"CTI Maestro"**, el sistema operativo interno (servidor FastMCP en Python + SQLite multi-cliente) de **CTI Soluciones** sobre el dominio **`ctisoluciones.dev`**, especializado al **100 % en Landings y Sitios Web Corporativos estáticos de ultra-alto rendimiento con Astro + Tailwind CSS v4 en Cloudflare Pages** (cero Next.js, cero aplicaciones complejas con bases de datos de clientes):

**prospecto → cotización → contrato → descubrimiento → diseño en Figma → construcción en Astro (`*.astro`) → QA → entrega → póliza anual → reporte de renovación**

El repositorio `vision` contendrá **únicamente el código, las plantillas, los agentes y las skills de la agencia**. Ningún dato de clientes volverá a guardarse en git: la lista de clientes, proyectos, pólizas y auditorías vivirá en la base de datos de VISION (con respaldo continuo a Cloudflare R2), y el sitio Astro de cada cliente vivirá en su propio repositorio privado (`cli-<slug>-web`).

> [!IMPORTANT]
> **Veredicto ejecutivo: Reconstrucción híbrida ("strangler"), NO desde cero, y migración del stack objetivo de Next.js a 100 % Astro.**
> - **Qué se conserva (~40 %):** funciones puras de dominio (cálculo exacto de contraste WCAG 2.2 AA, evaluación de preparación `audit_client_readiness`, guía de escucha `get_client_intake_guide`, plantillas JSON/Markdown y la base de tests unitarios).
> - **Qué se actualiza en conocimiento (~15 %):** los seeds `03`, `04`, `09` y `10` de `src/seed_data/` y `project_specs.py` se migran de Next.js (`.tsx`) a **Astro 5 + Tailwind CSS v4 (`src/components/landing/*.astro`) + Cloudflare Pages + integraciones de WhatsApp**.
> - **Qué se reescribe (~45 %):** la capa de persistencia SQLite (hoy carece de `client_id`/`project_id`, no tiene migraciones y usa `hash()` no determinista), la capa de tools MCP (contratos Pydantic tipados, `ToolError` reales y la máquina de estados `project_next_step`) y el empaquetado Docker/CI.

| Dimensión Auditada | Calificación | Diagnóstico Principal |
|---|:--:|---|
| **1. Alineación al Negocio** | **5 / 10** | La escucha al cliente y WCAG son excelentes; el resto está fijado a Next.js, mide rendimiento con `if` heurísticos o arrastra herramientas de uso personal. |
| **2. Aislamiento Multi-Cliente** | **1 / 10** | **Inexistente.** Filtración comprobada entre clientes y seeds fantasma de intranet en el índice FTS5. |
| **3. Calidad de Código y Seguridad** | **5 / 10** | Código legible, pero con desfase de esquema que rompe `log_incident_issue` en producción, errores devueltos como texto y datos de clientes versionados en git. |
| **4. Operación, Docker y CI/CD** | **3 / 10** | El volumen `/app/data` no está conectado a `VISION_DATA_DIR`, expone el puerto `8000` usando transporte `stdio`, corre como `root` y el backup de CI es ilusorio. |
| **5. Dominio `ctisoluciones.dev`** | **✅ Libre** | Disponible en RDAP (`404 Not Found`, ~$12.20 USD/año en Cloudflare), mientras que `ctisoluciones.com` pertenece a una empresa española y sigue hardcodeado en el `Dockerfile`. |

---

## Parte I — Auditoría Técnica Integral del Repositorio `vision` (Evidencia en Código)

### 1. Alineación al Negocio (Agencia Web B2B / PyMEs)

#### ✅ Qué sirve tal cual (valor comercial y operativo inmediato)
| Herramienta / Activo | Ubicación exacta | Por qué genera valor directo |
|---|---|---|
| `get_client_listening_guide` | [discovery_ingest.py#L36-L90](./src/tools/discovery_ingest.py#L36-L90) | Convierte una reunión comercial sin tecnicismos en variables técnicas accionables. |
| `audit_client_readiness_score` | [discovery_ingest.py#L92-L259](./src/tools/discovery_ingest.py#L92-L259) | Calcula puntaje `0–100%`, detecta campos faltantes (`missing_for_repo`) y redacta preguntas de seguimiento en español (`next_questions_for_client`). Elimina retrabajo. |
| `check_wcag_accessibility` | [ux_design_tool.py#L11-L79](./src/tools/ux_design_tool.py#L11-L79) | Matemática de luminancia relativa sRGB exacta según WCAG 2.2 AA (4.5:1 normal, 3.0:1 texto grande) sin redondeos falsos. |
| `audit_theme_palette` | [tokens_exporter.py#L77-L158](./src/tools/tokens_exporter.py#L77-L158) | Audita cruces de paleta corporativa (fondo/texto, botón primario, tarjetas, secundario). |
| Plantillas y Seeds | [client_discovery_template.json](./templates/client_discovery_template.json), [guia_reunion_cliente.md](./templates/guia_reunion_cliente.md), `src/seed_data/01..12` | Base metodológica lista para entrevistas con clientes. |

#### ⚠️ Qué sirve a medias (requiere corrección antes de entregar a clientes)
- **`check_performance_budget` es una heurística, no una auditoría real:** En [ux_design_tool.py#L133-L134](./src/tools/ux_design_tool.py#L133-L134) evalúa `inp_risk = "HIGH" if estimated_js_kb > 300 or animations_count > 10`. No mide ningún sitio real. No debe entregarse a un cliente como reporte de Core Web Vitals.
- **`create_landing_page_specification` tiene el stack hardcodeado a Next.js:** En [project_specs.py#L55-L66](./src/tools/project_specs.py#L55-L66) fija `"Next.js App Router"`, `"hosting_target": "Vercel, AWS S3/CloudFront o Hostinger"` y `"locale": "es_MX"` (L74). Excluye **Astro** (ideal para landings y sitios corporativos estáticos) y excluye **Cloudflare Pages / Coolify**.
- **`generate_design_tokens_w3c` no valida colores ni tipos compuestos:** En [ux_design_tool.py#L94-L115](./src/tools/ux_design_tool.py#L94-L115) acepta cualquier string como hex, etiqueta como `fontSize` todo token tipográfico cuyo nombre no contenga `"family"` (L105), y fija `"CTI Soluciones"` en `$description` en vez del nombre del cliente.
- **`export_tokens_to_stylesheet` exporta formato Tailwind v3 obsoleto:** En [tokens_exporter.py#L49-L68](./src/tools/tokens_exporter.py#L49-L68) genera `export const themeColors = {...}` (JS de Tailwind v3) en lugar de directivas CSS `@theme {}` de **Tailwind CSS v4**, emite clases `.bg-primary` aunque no exista el token `primary` (L67–68) y exporta tamaños de fuente con prefijo `--font-*` (L38).

#### 🗑️ Qué sobra (Over-engineering y rastros personales / de intranet)
| Elemento | Evidencia en el repositorio | Acción |
|---|---|---|
| `detect_system_environment` | [system_info.py#L14-L57](./src/tools/system_info.py#L14-L57): detecta `Omarch / Arch Linux` y `pacman / yay`. | **Eliminar.** Cero utilidad para entregar sitios a clientes. |
| `make_git_checkpoint` | [devops_tool.py#L158](./src/tools/devops_tool.py#L158): ejecuta `git add .` y `git commit` desde el LLM. | **Eliminar.** Riesgo de commitear bases de datos o archivos sensibles. |
| `src/auto_commit.py` | [auto_commit.py#L30-L34](./src/auto_commit.py#L30-L34): hace `git add . && commit && push` cada 30 min. | **Eliminar.** Causó que `vision_memory.db` y `logs/vision.log` se subieran en 6 commits `auto:`. |
| Issue tracker bilingüe + `ISSUES.md` | [main.py#L181](./src/main.py#L181) y [issue_tracker.py#L52-L109](./src/tools/issue_tracker.py#L52-L109): exige `description_en` y escribe en `ISSUES.md` del repo (donde además hay rastros de `dashboard/page.tsx` en [ISSUES.md#L77](./ISSUES.md#L77)). | **Reemplazar** por tabla `incidents` en SQLite asociada a `project_id`, solo en español. |
| `consult_architecture` | [architecture_tool.py#L7-L20](./src/tools/architecture_tool.py#L7-L20): hace exactamente el mismo `store.query_memory` que `query_vision_memory`; su docstring aún menciona `"Deep Search, RBAC"`. | **Fusionar** en una sola tool `search_knowledge(query, project)`. |
| `check_project_health` | [devops_tool.py#L13-L130](./src/tools/devops_tool.py#L13-L130): diagnostica el repo `vision`, no el sitio del cliente. | **Mover** a comando CLI `vision doctor`. |
| `src/future/README.md` | [src/future/README.md#L1-L156](./src/future/README.md#L1-L156): planea ChromaDB + `sentence-transformers` (imagen Docker de ~2 GB). | **Eliminar.** SQLite FTS5 BM25 resuelve el volumen de una agencia en milisegundos y ~150 MB de RAM. |
| `prompt_master.md` y `SPEC.md` | [prompt_master.md](./prompt_master.md) (953 líneas) y [SPEC.md](./SPEC.md): especificaciones antiguas de transición. | **Eliminar** y consolidar en `README.md` limpio. |

---

### 2. Aislamiento Multi-Cliente (Crítico)

#### Estado actual de `vision_memory.db`
El esquema actual en [vector_store.py#L34-L48](./src/memory/vector_store.py#L34-L48) e [issue_tracker.py#L28-L40](./src/tools/issue_tracker.py#L28-L40) es una tabla global plana sin `client_id` ni `project_id`:
```sql
CREATE TABLE memory (doc_id TEXT PRIMARY KEY, text TEXT NOT NULL, metadata TEXT);
CREATE VIRTUAL TABLE memory_fts USING fts5(doc_id UNINDEXED, text, tokenize = 'porter unicode61');
CREATE TABLE issues (id INTEGER PRIMARY KEY AUTOINCREMENT, issue_number INTEGER UNIQUE, title TEXT NOT NULL, ...);
```

#### 6 Fallas Críticas Comprobadas en la Base de Datos Actual
1. **Filtración cruzada de clientes (Reproducida):** Al ejecutar `store.query_memory("paleta colores cliente")`, el primer resultado devuelto es `"Project: Café Cabús. Lesson/Decision: Landing page 100% estática..."`. `query_memory` ([vector_store.py#L80-L135](./src/memory/vector_store.py#L80-L135)) no acepta ningún filtro de cliente o proyecto.
2. **Seeds fantasma de la antigua Intranet en FTS5 (Reproducida):** `memory` tiene 20 filas, pero `memory_fts` tiene **23 filas**. Quedaron 3 documentos huérfanos en el índice FTS5 (`seed_03_deep_search_rag.md`, `seed_12_variable_nombre_empresa.md`, `seed_12_company_name_variable.md`). Como `query_memory` selecciona `SELECT text FROM memory_fts` ([vector_store.py#L101-L106](./src/memory/vector_store.py#L101-L106)) sin hacer `JOIN` con `memory`, al buscar `"RLS supabase"` sigue respondiendo con arquitectura de intranet borrada.
3. **Colisión por nombre comercial:** `doc_id` se construye como `f"discovery_{company_name.lower().replace(' ', '_')}"` ([discovery_ingest.py#L323](./src/tools/discovery_ingest.py#L323)) y `f"spec_landing_{clean_name...}"` ([project_specs.py#L87](./src/tools/project_specs.py#L87)). Si un mismo cliente tiene 2 proyectos (ej. una landing de campaña y su sitio corporativo), `INSERT OR REPLACE` sobrescribe y destruye el anterior.
4. **Duplicación por `hash()` no determinista de Python:** En [retrospect_tool.py#L13](./src/tools/retrospect_tool.py#L13) y [knowledge_tool.py#L33](./src/tools/knowledge_tool.py#L33) se usa `hash(lesson)`. En Python 3, `hash()` está salado con `PYTHONHASHSEED` aleatorio en cada arranque del proceso, generando IDs distintos para el mismo texto en cada reinicio (ya existen 4 filas duplicadas `retrospective_vision_*` en `vision_memory.db`).
5. **Tokens y auditorías efímeras:** `generate_design_tokens_w3c`, `check_wcag_accessibility`, `audit_theme_palette` y `check_performance_budget` no guardan sus resultados en SQLite, impidiendo llevar historial de calidad por cliente.
6. **Bug bloqueante por falta de migraciones (`updated_at`):** [issue_tracker.py#L28-L40](./src/tools/issue_tracker.py#L28-L40) usa `CREATE TABLE IF NOT EXISTS issues (..., updated_at TEXT)`, pero la tabla ya creada en `vision_memory.db` no tiene la columna `updated_at`. Al invocar `record_issue` ([issue_tracker.py#L131-L134](./src/tools/issue_tracker.py#L131-L134)) sobre la base de datos real, lanza: `⚠️ Error recording issue: table issues has no column named updated_at`. Los tests unitarios no lo detectaron porque crean una DB temporal desde cero.

---

### 3. Calidad de Código, Arquitectura y Seguridad (Python / FastMCP)

| Severidad | Hallazgo | Archivo y líneas |
|:--:|---|---|
| 🔴 | **Desfase de esquema SQLite** rompe `log_incident_issue` y `update_recorded_issue` contra la DB real. | [issue_tracker.py#L131-L134](./src/tools/issue_tracker.py#L131-L134), [L159-L170](./src/tools/issue_tracker.py#L159-L170) |
| 🔴 | **Tragado de errores en MCP:** `_safe_tool_call` captura cualquier excepción y devuelve un `str` `"⚠️ Internal error..."`. El protocolo MCP recibe una respuesta exitosa (`isError=False`) y el LLM interpreta el mensaje de error como contenido válido. | [main.py#L59-L65](./src/main.py#L59-L65), [issue_tracker.py#L143](./src/tools/issue_tracker.py#L143) |
| 🔴 | **Datos de clientes y logs en Git:** `vision_memory.db` (311 KB, 11 commits) y `logs/vision.log` (970 KB) están trackeados. [.gitignore](./.gitignore) ignora `*.db-wal` pero **no** `*.db` ni `logs/`. | [.gitignore#L1-L9](./.gitignore#L1-L9) |
| 🟠 | **Contratos de entrada/salida sin tipado estructurado:** Uso de `payload: dict`, `sections: list = None` (sin `Optional` ni tipos internos) y retorno de `json.dumps(...)` como `str` en lugar de modelos `Pydantic` (`structuredContent`). | [main.py#L85-L175](./src/main.py#L85-L175) |
| 🟠 | **Efectos secundarios en tiempo de importación:** `import src.main` instancia `VisionMemoryStore()`, abre conexiones SQLite, crea directorios de logs y ejecuta `seed_vision_mind()` en el top-level del módulo. | [main.py#L30-L56](./src/main.py#L30-L56) |
| 🟠 | **Tokenizer FTS5 en inglés para contenido en español:** `tokenize = 'porter unicode61'` aplica el algoritmo de stemming Porter (exclusivo del inglés) a briefs y guías en español; debe ser `unicode61 remove_diacritics 2`. | [vector_store.py#L46](./src/memory/vector_store.py#L46) |
| 🟠 | **Inconsistencia de defaults:** `log_incident_issue` define `status: str = "Resolved"` en el wrapper MCP, pero `record_issue` define `status: str = "Open"`. | [main.py#L181](./src/main.py#L181) vs [issue_tracker.py#L118](./src/tools/issue_tracker.py#L118) |
| 🟡 | **Dependencias y variables muertas:** `python-dotenv==1.2.2` en `requirements.txt` nunca se importa; las variables de [.env.example](./.env.example) (`VISION_DEBUG`, `PORT`, `AUTO_COMMIT_INTERVAL_MINUTES`) no se leen en ningún archivo de `src/`. | [requirements.txt#L2](./requirements.txt#L2), [.env.example#L1-L11](./.env.example#L1-L11) |
| 🟡 | **Logging sin rotación:** `logging.FileHandler` crece indefinidamente (ya va en ~1 MB). Debe usar `RotatingFileHandler` o solo `stderr` en contenedores. | [logger.py#L20](./src/logger.py#L20) |
| 🟡 | **Rutas locales hardcodeadas:** `/home/carlosgomezc7/Projects/vision` está escrito de forma literal en los archivos de configuración MCP. | [.agents/mcp.json#L5-L7](./.agents/mcp.json#L5-L7), [mcp_config.json#L4-L6](./.agents/mcp_config.json#L4-L6) |

- **Evaluación de Seguridad:** No existe vulnerabilidad de inyección SQL en `src/` (todas las consultas usan parámetros `?` y FTS5 sanea con `re.findall(r"\w+", query_text)` en [vector_store.py#L94-L96](./src/memory/vector_store.py#L94-L96)). El riesgo real actual es **fuga de PII de clientes en el historial de Git** y **ausencia de autenticación Bearer** si el servidor se expone por red en un VPS.

---

### 4. Operación, Docker y CI/CD

#### Problemas verificados en [Dockerfile](./Dockerfile)
1. **Pérdida de datos por volumen desconectado (Crítico):** [Dockerfile#L53](./Dockerfile#L53) declara `VOLUME ["/app/data"]`, pero nunca define `ENV VISION_DATA_DIR=/app/data`. Por ello, [config.py#L14](./src/config.py#L14) resuelve `DATA_DIR = PROJECT_ROOT` (`/app`) y guarda la base de datos en `/app/vision_memory.db` **fuera del volumen**. Al actualizar o recrear el contenedor en Coolify, se pierden todos los clientes.
2. **Incompatibilidad de transporte (`stdio` vs puerto `8000`):** [Dockerfile#L60](./Dockerfile#L60) declara `EXPOSE 8000`, pero [main.py#L232](./src/main.py#L232) ejecuta `mcp.run()` sin argumentos (transporte `stdio` por defecto). En un VPS, el contenedor termina inmediatamente al cerrarse `stdin` y nada escucha en el puerto 8000.
3. **Healthcheck engañoso:** [Dockerfile#L63-L64](./Dockerfile#L63-L64) solo ejecuta `python -c "import fastmcp"`, sin verificar que el proceso servidor ni SQLite respondan.
4. **Ejecución como `root`:** No crea un usuario sin privilegios (`USER vision`).
5. **Paquetes innecesarios:** Instala `build-essential gcc g++` en el stage builder ([Dockerfile#L11-L16](./Dockerfile#L11-L16)) para `chromadb` (que no se usa) y `git` en runtime ([Dockerfile#L40-L42](./Dockerfile#L40-L42)) cuando `.dockerignore` excluye `.git`. Además copia `src/seed_data/` dos veces (L45 y L50).

#### Problemas verificados en GitHub Actions
- **[docker-build.yml](./.github/workflows/docker-build.yml):** Construye y publica `:latest` en GHCR en cada push a `main` **sin ejecutar `pytest` ni un linter**. Un bug roto se despliega directo a la imagen de producción.
- **[backup_sync.yml](./.github/workflows/backup_sync.yml):** Exporta a JSON el archivo `vision_memory.db` que está **dentro del checkout de git** ([backup_sync.yml#L25](./.github/workflows/backup_sync.yml#L25)). No respalda la base de datos viva del VPS y expone datos de clientes en artefactos de GitHub Actions. Debe eliminarse y reemplazarse por **Litestream → Cloudflare R2**.

---

## Parte II — Estrategia Comercial, Operativa y Cloud en `ctisoluciones.dev` (Tus 10 Puntos)

### 1. Dominio `ctisoluciones.dev`, Correo Expuesto y Seguridad Anti-Ataques

#### Disponibilidad y conflicto con `.com`
- **`ctisoluciones.dev` está LIBRE:** Verificado contra el servidor RDAP oficial de Google Registry (`https://pubapi.registry.google/rdap/domain/ctisoluciones.dev` → `HTTP 404 Not Found`). Costo en **Cloudflare Registrar**: **~$12.20 USD/año** (precio mayorista sin recargo en renovación, con privacidad WHOIS y DNSSEC incluidos).
- **`ctisoluciones.com` pertenece a otra empresa:** Registrado en Nominalia Internet SL (`185.20.117.13`) por una empresa tecnológica/fintech española (*CTI Tecnología y Gestión*).

#### ¿Qué riesgo corre `carlos@ctisoluciones.com` o `carlos@ctisoluciones.dev` si queda expuesto?
En [Dockerfile#L30](./Dockerfile#L30) hoy aparece `LABEL maintainer="Carlos Gómez <carlos@ctisoluciones.com>"`.
1. **Fuga hacia un tercero (`.com`):** Cualquier persona o sistema automatizado que escriba a esa dirección envía información a la empresa española dueña de `ctisoluciones.com`.
2. **Scraping, Phishing y Fuerza Bruta:** Los bots raspan repositorios y metadatos de imágenes Docker en GHCR para recolectar correos personales (`carlos@...`) y lanzar campañas de phishing dirigidas (falsos avisos de vencimiento de dominio, Cloudflare o GitHub) o intentar reutilización de contraseñas.
3. **Suplantación de identidad (Spoofing / BEC) contra tus clientes:** Si compras `ctisoluciones.dev` y no configuras registros de autenticación de correo, un atacante puede enviar un correo falso que aparenta venir de `carlos@ctisoluciones.dev` a un cliente tuyo pidiéndole pagar la póliza anual en otra cuenta bancaria.

#### Blindaje obligatorio de correo y dominio
- **Cero correos personales en código o imágenes Docker:** En el `Dockerfile` y `pyproject.toml` se usará un buzón funcional (`dev@ctisoluciones.dev`) o solo la URL `https://ctisoluciones.dev`. Tu buzón personal `carlos@` será **solo interno**.
- **Buzones por rol** (creados gratis con **Cloudflare Email Routing** hacia tu bandeja protegida con 2FA, y envío SMTP autenticado vía Zoho Mail / Google Workspace / Resend):
  - `hola@ctisoluciones.dev` → contacto comercial en la web.
  - `soporte@ctisoluciones.dev` → recepción exclusiva de los 3 cambios mensuales de póliza.
  - `facturacion@ctisoluciones.dev` → pagos, contratos y CFDI.
  - `dev@ctisoluciones.dev` → alertas técnicas y metadatos.
- **Registros DNS anti-suplantación desde el minuto 1:**
  - **SPF** (`v=spf1 ... -all` con `-all` estricto).
  - **DKIM** (llave criptográfica de 2048 bits del proveedor de correo).
  - **DMARC** en modo rechazo (`v=DMARC1; p=reject; rua=mailto:dev@ctisoluciones.dev`).
  - **DNSSEC** activo en Cloudflare + Registrar Lock + 2FA con app autenticadora o llave física.
- **Reglas técnicas del TLD `.dev`:**
  - **HSTS Preload obligatorio:** Todo `.dev` exige HTTPS en cualquier navegador. En Cloudflare usar siempre SSL/TLS **Full (strict)**. Nunca usar `*.ctisoluciones.dev` sobre HTTP plano en local.
  - **Subdominios planos de primer nivel:** El certificado Universal SSL gratuito de Cloudflare cubre `ctisoluciones.dev` y `*.ctisoluciones.dev`, pero **no** cubre segundo nivel (`cliente.staging.ctisoluciones.dev`). Por eso todos los previews usarán primer nivel con prefijo: `https://preview-<slug>.ctisoluciones.dev`.

---

### 2. ¿Cómo funciona la Infraestructura Cloud? (¿Una máquina Linux por sitio? ¿Se caen? ¿Cuánto cuesta?)

#### No se crea una máquina Linux por cada sitio web
Crear un VPS por cliente multiplicaría tu costo por N y tu carga de mantenimiento (parches de kernel, disco lleno, SSH) por N. La arquitectura moderna de agencia separa **sitios estáticos** de **aplicaciones dinámicas**:

| Tipo de Proyecto | Dónde se aloja | ¿Usa máquina Linux tuya? | Costo mensual de hosting para ti |
|---|---|---|---|
| **100 % de los sitios de tus clientes (Landings y Sitios Corporativos en Astro)** | **Cloudflare Pages** (red edge global en +300 ciudades, conectada al repo GitHub del cliente) | **No.** No hay servidor Linux que administrar ni que pueda quedarse sin RAM. | **$0.00 USD** (ancho de banda ilimitado para archivos estáticos, SSL automático, hasta 500 builds/mes gratis). |
| **Formularios de contacto e integraciones con WhatsApp API** | **Cloudflare Pages Functions** (`functions/api/*` dentro del mismo proyecto Astro en el Edge) | **No** (ejecución serverless en el edge de Cloudflare). | **$0.00 USD** (hasta 100,000 peticiones/día gratis). |
| **Servidor `VISION` ("CTI Maestro") + Monitoreo (`Uptime Kuma`)** | **1 solo VPS Linux ligero** (Ubuntu LTS en Hetzner Cloud con Coolify) — *o incluso ejecución local en tu laptop si aún no quieres pagar VPS*. | **Solo 1 máquina pequeña** para tu herramienta interna `VISION` y tu monitor `Uptime Kuma` (los sitios de los clientes **no** dependen de este VPS para estar en línea). | **~€4.50 / mes** (~$5 USD/mes, Hetzner CX22). *Si tu VPS se apaga, ningún sitio de cliente se cae porque los clientes viven en Cloudflare Pages.* |

#### ¿Cómo funcionan las integraciones de WhatsApp en Astro? (3 Niveles sin Next.js)

Con **Astro + Cloudflare Pages** puedes ofrecer desde el botón básico hasta automatización empresarial con la API oficial de WhatsApp, **sin pagar servidores**:

| Nivel de WhatsApp | Cómo funciona en Astro | Qué experiencia tiene tu cliente | Costo técnico |
|---|---|---|---|
| **Nivel 1: Enlace Inteligente Pre-llenado (`wa.me`) — *Incluido en todo sitio*** | Componente `WhatsAppCTA.astro` (botón flotante accesible + mini-modal opcional en Vanilla JS de <2 KB). El visitante elige el servicio o escribe su nombre y se abre `https://wa.me/521XXXXXXXXXX?text=Hola...` registrando el evento de conversión en Analytics. | El prospecto le escribe directo al WhatsApp del negocio con el mensaje ya redactado según la sección que estaba viendo. | **$0** (100 % HTML/JS estático). |
| **Nivel 2: Notificación Instantánea al WhatsApp del Dueño vía API (Formulario → WhatsApp)** | El formulario en Astro (`ContactForm.astro`) hace `POST` a una **Cloudflare Pages Function** (`functions/api/lead.ts`) en el mismo repositorio. Esa función guarda en secreto el token y llama a **Meta WhatsApp Cloud API** (o Twilio / CallMeBot / Resend). | Cuando alguien llena el formulario en la web a las 11 PM, al dueño del negocio le llega al instante una alerta estructurada a su WhatsApp (*"🔔 Nuevo Lead desde tu web: Juan Pérez, Tel: ..., Interés: ..."*) + copia por correo. | **$0 en Cloudflare** (Meta da gratis las notificaciones iniciadas o puedes usar plantilla utility de centavos). **Se vende como extra o en paquete Corporativo.** |
| **Nivel 3: Confirmación por WhatsApp al Prospecto + Registro en CRM / Google Sheets** | La misma Cloudflare Pages Function (`functions/api/lead.ts`) dispara 2 llamadas HTTP al recibir el formulario: (1) envía una plantilla oficial de WhatsApp al visitante (*"Hola Juan, recibimos tu solicitud en [Empresa], en breve te contactamos"*) y (2) inserta la fila en Google Sheets / Notion / HubSpot. | Automatización B2B completa sin que el sitio deje de ser estático en Astro. | **$0 de servidor** (solo costo por mensaje de plantilla de Meta si aplica). |

```mermaid
flowchart TB
  subgraph GH["GitHub Org: github.com/ctisoluciones"]
    R_VISION["vision (Privado)\nCTI Maestro MCP"]
    R_AGENCIA["ctisoluciones-web (Privado)\nSitio de tu agencia"]
    R_CLI["cli-<cliente>-web (Privado)\n1 repo por cada cliente"]
  end

  subgraph CF["Cloudflare (DNS + CDN Edge + Zero Trust + R2)"]
    CF_PAGES_AG["Cloudflare Pages ($0)\nhttps://ctisoluciones.dev"]
    CF_PAGES_CLI["Cloudflare Pages ($0)\nhttps://preview-<cliente>.ctisoluciones.dev\ny https://dominio-del-cliente.com"]
    CF_ACCESS["Cloudflare Access (OTP Gratis)\nProtege panel y portal"]
    CF_R2[("Cloudflare R2 ($0 hasta 10 GB)\nBackup continuo SQLite")]
    CF_MAIL["Cloudflare Email Routing\nhola@ | soporte@ | facturacion@"]
  end

  subgraph VPS["1 Solo VPS Linux (Hetzner + Coolify · ~$6-10 USD/mes)"]
    COOLIFY["Traefik + Coolify\npanel.ctisoluciones.dev"]
    VISION_APP["Contenedor VISION MCP\nvision.ctisoluciones.dev\n+ SQLite WAL (/app/data)"]
    KUMA["Contenedor Uptime Kuma\nstatus.ctisoluciones.dev"]
    CUSTOM_APPS["Contenedores de Apps a la medida\n(solo clientes que paguen webapp)"]
  end

  R_AGENCIA -- "git push -> deploy estático" --> CF_PAGES_AG
  R_CLI -- "git push -> deploy estático" --> CF_PAGES_CLI
  R_VISION -- "GHCR image" --> VISION_APP
  VISION_APP -- "Litestream (tiempo real)" --> CF_R2
  KUMA -- "Vigila cada 60s y alerta a Telegram" --> CF_PAGES_CLI
  CF_MAIL -- "Worker soporte@" --> VISION_APP
  CF_ACCESS --> COOLIFY
```

#### ¿Qué tan probable es que se caigan tus sitios y cómo se escala a otra máquina?
1. **Sitios en Cloudflare Pages (`ctisoluciones.dev` y sitios de clientes):**
   - **Probabilidad de caída:** Extremadamente baja (**~99.9 % – 99.99 % anual**). No se caen por picos de tráfico ni porque se llene un disco. Solo sufren si ocurre una falla global de la red de Cloudflare (como el incidente global del **18 de noviembre de 2025**, que duró ~3 horas por un bug interno de configuración de Cloudflare y afectó al 20 % de Internet incluyendo ChatGPT y X).
   - **¿Necesitas otra máquina para ellos?** **No.** Ya viven replicados en cientos de servidores alrededor del mundo sin costo para ti.
2. **Tu VPS con Coolify (`VISION` y apps con base de datos):**
   - **Probabilidad de caída:** Hetzner tiene un SLA oficial de **99.9 % mensual** (máximo ~43 minutos de indisponibilidad de red/hardware al mes). El mayor riesgo real no es el proveedor, sino un error humano al actualizar o saturación de RAM.
   - **Cómo escalar o recuperarte sin gastar de más hoy:**
     - **Nivel 1 (Recomendado para arrancar — ~$7–12 USD/mes):** 1 VPS en Hetzner + snapshots automáticos semanales (+20 % del costo del VPS, ~$1.50 USD/mes) + **Litestream** replicando la base de datos SQLite de VISION segundo a segundo hacia **Cloudflare R2** (gratis hasta 10 GB). Si el VPS muere por completo, levantas otro VPS en Hetzner en 5 minutos, instalas Coolify y Litestream restaura tu base de datos intacta en menos de 1 minuto (RTO < 30–60 min).
     - **Nivel 2 (Escalado horizontal en Coolify — cuando tengas >5 webapps dinámicas):** Coolify permite conectar **un segundo servidor Linux ("worker node")** desde el mismo panel `panel.ctisoluciones.dev`. Así dejas el VPS 1 solo para `VISION` + control, y el VPS 2 para las aplicaciones de clientes, o pones un Cloudflare Load Balancer / failover DNS entre dos nodos.

#### Resumen de tus costos fijos mensuales para operar la agencia
| Rubro | Costo Mensual Estimado (USD) | Notas |
|---|---|---|
| Dominio `ctisoluciones.dev` | ~$1.02 / mes ($12.20 / año) | Cloudflare Registrar |
| Hosting de 1 a 50 Landings/Sitios estáticos | **$0.00 / mes** | Cloudflare Pages Free |
| VPS Hetzner (CPX21 o CX22) + Backups + R2 | **$6.00 – $11.00 / mes** | Aloja VISION, Uptime Kuma, Portal y primeras apps |
| Figma Professional (1 asiento con Figma MCP) | **$12.00 – $16.00 / mes** | Necesario para diseño profesional y Figma MCP |
| **TOTAL COSTO FIJO DE TU AGENCIA** | **~$19 a $28 USD / mes** (~$380–$560 MXN/mes) | Con 1 sola póliza anual vendida cubres el costo de todo el año. |

---

### 3. Póliza Anual y Regla de los 3 Cambios de Texto por Correo

Tu regla comercial es excelente porque protege tu margen de tiempo. Así queda formalizada en el contrato y automatizada en VISION:

- **Qué incluye la Póliza Anual Esencial:**
  1. Hosting de alto rendimiento (Cloudflare Pages CDN global) y certificado SSL activo.
  2. Renovación anual del dominio del cliente (hasta un tope de $450 MXN/año de costo de dominio; dominios premium pagan diferencia).
  3. Monitoreo de disponibilidad 24/7 cada 60 segundos (`Uptime Kuma`) y respaldos del código.
  4. **Hasta 3 solicitudes de cambio al mes** bajo cuatro condiciones estrictas:
     - **Alcance:** Exclusivamente cambios de **texto existente** (precios, teléfonos, horarios, párrafos descriptivos, avisos). No incluye diseño de nuevas secciones, edición fotográfica, cambios de estructura ni nuevas funciones.
     - **Tiempo máximo:** Cada solicitud debe tomar **≤ 30 minutos** de ejecución.
     - **Canal único:** Solicitud enviada por correo electrónico a **`soporte@ctisoluciones.dev`** desde los correos autorizados del cliente en el contrato. (No se aceptan cambios por audios de WhatsApp para mantener trazabilidad legal).
     - **No acumulables:** Si en un mes el cliente usa 0 o 1 cambio, los restantes expiran al cierre del mes calendario.
  5. **Reporte de Salud de Póliza:** Entregable PDF generado por VISION con uptime del periodo, estado SSL, puntaje Core Web Vitals y bitácora de cambios aplicados.

#### Automatización en VISION (`log_change_request` y `policy_status`)
Cuando entra un correo a `soporte@ctisoluciones.dev` (o cuando tú lo registras con la tool `log_change_request`):
1. VISION verifica que el remitente pertenezca a `policy_contacts` y que la póliza esté vigente (`ends_on >= hoy`).
2. Cuenta cuántos cambios `kind='text'` con `status IN ('received','done')` lleva en el mes (`period = 'YYYY-MM'`).
3. Si lleva `< 3`: registra el ticket (ej. `Cambio 2/3 del mes de noviembre`), calcula la fecha compromiso (≤ 48 h hábiles) y genera el texto de confirmación para responder al cliente.
4. Si ya usó `3/3` o pide algo fuera de alcance (`kind='out_of_scope'`): genera automáticamente una cotización rápida por hora/cambio extra antes de tocar el código.

---

### 4. Diagramas Entregables al Cliente (UML Comprensible vs Técnico)

Entregar diagramas te diferencia del 95 % de freelancers y agencias que solo mandan un presupuesto en texto, pero hay que adaptar el tipo de diagrama al cliente:

- **Para PyMEs (Landings y Sitios Corporativos) — "Arquitectura Visual de Negocio":**
  Un dueño de negocio no entiende un diagrama de clases UML, pero le encanta ver **3 diagramas claros** en su propuesta y en su carpeta de entrega (generados automáticamente por la nueva tool `generate_project_diagrams` en Mermaid/SVG):
  1. **Mapa de Navegación y Estructura (Sitemap Visual):** Qué secciones tiene la página y qué objetivo cumple cada una.
  2. **Diagrama de Flujo de Conversión (Recorrido del Cliente):** Cómo pasa un visitante desde Google/Redes → Hero → Propuesta de Valor → Clic en WhatsApp / Formulario → Correo del cliente.
  3. **Diagrama de Infraestructura y Propiedad:** Muestra visualmente cómo su dominio apunta a Cloudflare CDN + SSL y cómo CTI Soluciones vigila el sitio 24/7.
- **Para Aplicaciones a la Medida (Webapps B2B) — UML Formal:**
  - Diagrama de **Casos de Uso** (roles y permisos).
  - Diagrama de **Secuencia** (flujos críticos como pagos, reservas o cotizaciones).
  - Diagrama **Entidad-Relación (`erDiagram`)** de la base de datos.

---

### 5. Kit Documental, Contrato y Plataforma de Seguimiento del Proyecto

#### Kit Documental Automatizado en `templates/legal/` y `templates/comercial/`
La nueva tool `generate_client_documents(project, doc_type)` llenará automáticamente plantillas Markdown/HTML listas para exportar a PDF con los datos del cliente almacenados en VISION:
1. **Propuesta Comercial y Cotización Formal** (con los diagramas de §4 y desglose de inversión + póliza).
2. **Contrato de Prestación de Servicios de Desarrollo Web y Póliza Anual** (adaptado a México: pago 50 % anticipo / 50 % contra entrega en `preview-<cliente>.ctisoluciones.dev` antes de apuntar al dominio final; límite de 2 rondas de revisión de diseño en Figma; cesión de derechos patrimoniales del sitio al liquidar el 100 % mientras CTI conserva su motor y librerías; cláusula de suspensión por falta de pago de póliza; aviso de privacidad simplificado). *Nota: se entrega como plantilla base robusta para validación final con tu contador/abogado según tu régimen fiscal.*
3. **Anexo Técnico de Póliza Anual** (las reglas exactas de los 3 cambios de texto de ≤30 min vía `soporte@ctisoluciones.dev` y tarifa por hora extra).
4. **Acta de Entrega y Aceptación (Sign-off)** (firmada al publicar el sitio, con los puntajes de Lighthouse/WCAG/SEO aprobados; marca el inicio de la póliza anual).

#### Plataforma de Seguimiento del Progreso para el Cliente
En lugar de pagar un SaaS externo o mantener un sistema complejo con contraseñas desde el día 1, usaremos una arquitectura en 2 escalones conectada directamente a la tabla `projects.stage` de VISION:
- **Escalón 1 (Inmediato — Cero fricción):** Cada vez que un proyecto avanza de etapa en VISION (`descubrimiento → diseño → construcción → qa → entregado`), la tool `export_project_status_page(project)` genera una página estática limpia en **`https://portal.ctisoluciones.dev/<slug-cliente>`** (o `preview-<slug>.ctisoluciones.dev/avance`) protegida con **Cloudflare Access (Zero Trust, gratis hasta 50 usuarios)**: el cliente pone su correo, recibe un código PIN de 6 dígitos en su bandeja y ve:
  - Barra de progreso visual (en qué etapa está su proyecto hoy).
  - Checklist de entregables recibidos y pendientes (ej. "Falta enviar logo en SVG", "Diseño en Figma pendiente de aprobación").
  - Link directo a su diseño en Figma y a su entorno de pruebas `preview-<slug>.ctisoluciones.dev`.
  - Contador de su póliza activa (`Cambios de texto usados este mes: 1 de 3`).

---

### 6. Diseño en Figma (No Solo Promptear) y Niveles de Activos del Cliente

Diseñar primero en Figma y obtener aprobación antes de programar evita el peor problema de las agencias: rehacer código 4 veces porque al cliente "no le gustó cómo se veía".

#### Cómo se conecta Figma con VISION y con el cliente
```mermaid
flowchart LR
  A["1. Cliente entrega activos\n(Logo, PPT, brochure, web actual)"] --> B["2. Tool: brand_intake\nClasifica Nivel A/B/C y extrae\ncolores + contraste WCAG"]
  B --> C["3. Tool: generate_design_tokens_w3c\nExporta JSON de variables\ncompatibles con Figma"]
  C --> D["4. Diseño en Figma\n(2 propuestas de Hero + layout)\nAprobación del cliente (máx 2 rondas)"]
  D --> E["5. Figma MCP Server Oficial\n(https://mcp.figma.com/mcp)\nAgente lee nodos + variables de Figma"]
  E --> F["6. Código Astro / Next.js + Tailwind v4\nFiel al Figma aprobado"]
```

#### Checklist exacto: ¿Qué pedirle al cliente según lo que ya tenga?
Esto se incorpora directamente en `templates/client_discovery_template.json` y en la nueva tool `brand_intake(project, assets)`:

| Nivel del Cliente | Qué tiene el cliente hoy | Qué debes pedirle exactamente | Cómo actúa VISION + IA | Impacto en Tiempo y Precio |
|---|---|---|---|---|
| **Nivel A: Marca Consolidada** | Manual de identidad corporativa o diseño previo. | 1. Logo vectorial (`.SVG`, `.AI` o `.PDF`).<br>2. Manual de marca (colores HEX, fuentes).<br>3. Fotos reales en alta resolución. | Se cargan sus HEX directo en `audit_theme_palette`. Si algún color falla WCAG 2.2 AA (4.5:1), VISION calcula el matiz accesible más cercano para botones/texto sin alterar su marca. | **Tiempo base (1x)**.<br>**Precio base** del paquete. |
| **Nivel B: Tiene Logo / Presentación / Folleto (El 70 % de las PyMEs)** | No tiene manual de marca, pero tiene un logo (PNG/JPG), una presentación PowerPoint/Canva, hojas membretadas o redes sociales. | 1. El archivo más nítido que tenga de su logo.<br>2. Su presentación de ventas (PDF/PPT), catálogo o tarjeta.<br>3. 2 o 3 páginas web que le gusten visualmente. | `brand_intake` extrae los colores dominantes del logo/presentación, propone 2 combinaciones armónicas validadas con WCAG 2.2 AA + 1 par tipográfico de Google Fonts y arma un **Mini Brand Kit** en Figma antes de diseñar la página. | **+2 a 3 días** de diseño.<br>**+15 % a +25 %** sobre el precio base (se cobra como *"Adecuación de Identidad Digital"*). |
| **Nivel C: Desde Cero** | Negocio nuevo o sin ningún material gráfico ni logo usable. | 1. Nombre comercial y giro.<br>2. 3 adjetivos de personalidad de marca.<br>3. Colores que NO le gustan.<br>4. 3 referencias visuales. | Se cotiza como servicio adicional de **Identidad Visual Base** (diseño de logotipo tipográfico/símbolo + paleta W3C DTCG + tipografías + guía de estilo en Figma) asistido por exploración con IA y refinado en Figma. | **+4 a 6 días**.<br>**+$3,500 a $7,000 MXN extra** (+40 %–60 % sobre una landing base). |

---

### 7. Estudio de Mercado (Mystery Shopping) y Precios de Referencia en México

#### Precios actuales del mercado mexicano (2026 — Referencia para tu posicionamiento)
- **Landing Page (1 página orientada a conversión):** **$5,000 a $25,000 MXN** (promedio de agencia formal: **$8,500 a $15,000 MXN**).
- **Sitio Web Corporativo (5 a 10 secciones/páginas):** **$18,000 a $55,000 MXN**.
- **Póliza Anual / Mantenimiento:** **$500 a $2,500 MXN/mes** (**$6,000 a $25,000 MXN/año**).

#### Metodología y Tool en VISION para tu Estudio de Mercado (`record_competitor_quote` y `analyze_market_benchmark`)
Para que marques o escribas por WhatsApp a agencias de tu ciudad y nacionales como "cliente misterioso" y tengas datos reales en VISION:
1. **Guion estandarizado de llamada / WhatsApp** (incluido en la nueva skill `estudio-mercado`):
   - *Escenario fijo:* "Hola, busco cotizar la página web para una empresa de servicios B2B (5 secciones: Inicio, Servicios, Nosotros, Casos/Galería y Contacto con botón de WhatsApp y formulario). Ya tengo mi logo y una presentación en PDF, pero no tengo manual de marca ni diseño web."
   - *7 preguntas clave a sacarle al vendedor:*
     1. ¿Cuál es el precio total del desarrollo y qué forma de pago manejan?
     2. ¿En qué tecnología lo hacen (WordPress/plantilla o código a la medida) y si diseñan primero en Figma?
     3. ¿En cuántos días lo entregan y cuántas rondas de cambios de diseño incluye?
     4. ¿El primer año ya incluye dominio, hosting y SSL?
     5. ¿Cuánto cuesta la renovación o póliza a partir del año 2 (o mes a mes)?
     6. ¿Qué incluye esa póliza (cuántos cambios al mes me permiten hacer y en cuánto tiempo los aplican)?
     7. ¿El dominio queda registrado a mi nombre o a nombre de la agencia?
2. **Almacenamiento y análisis en VISION:**
   - Guardas cada llamada con `record_competitor_quote(...)` en la tabla `competitors` (aislada de `clients`).
   - Ejecutas `analyze_market_benchmark(city)` y VISION calcula la mediana, el cuartil bajo/alto y te recomienda tus 3 precios de lista (*Landing*, *Corporativo*, *Póliza Anual*) destacando tus diferenciadores (Astro 100/100 en velocidad vs WordPress lento, diseño previo en Figma, portal de avance y 3 cambios mensuales incluidos).

---

### 8. Limpieza Total del Repo como "CTI Maestro" y Cómo Queda la Lista de Clientes en Cloud

#### Regla de Oro de Arquitectura
- **En Git (`github.com/ctisoluciones/vision`):** CERO nombres de clientes reales, CERO bases de datos `.db`, CERO archivos `.log`. Solo código Python, esquemas de migración SQL vacíos, plantillas genéricas de CTI Soluciones, los 12 seeds metodológicos y tests con datos sintéticos (`Cliente Demo SA`).
- **En Cloud (dentro del volumen persistente `/app/data/vision.db` en tu VPS Coolify, replicado a Cloudflare R2):** Ahí vive tu **padrón maestro de clientes** (tabla `clients`), sus proyectos (`projects`), sus pólizas (`policies`), sus solicitudes de cambio (`change_requests`) y sus auditorías (`audits`). Lo consultas en cualquier momento desde tu laptop con la tool MCP `list_clients()` o `list_projects()`.
- **El código web de cada cliente:** Vive en un repositorio separado por cliente dentro de tu organización de GitHub (`github.com/ctisoluciones/cli-<slug>-web`), conectado a Cloudflare Pages.

#### Tabla exacta de rastros que se eliminarán del repositorio `vision` en la Fase 0
| Archivo con rastros ajenos o basura | Qué contiene hoy | Acción exacta |
|---|---|---|
| `vision_memory.db` | 4 registros de *Café Cabús*, 3 seeds huérfanos de intranet en `memory_fts`, 4 retrospectivas duplicadas. | `git rm --cached vision_memory.db` y agregar `*.db` a `.gitignore`. (Si *Café Cabús* es cliente real, se exporta a tu carpeta local privada `~/.local/share/vision/` fuera de git). |
| `logs/vision.log` | 970 KB de logs con trazas de `02_intake_intranet.md`, `11_saas_multitenant_architecture.md` y *Café Cabús*. | `git rm -f logs/vision.log` y agregar `logs/` a `.gitignore`. |
| `ISSUES.md` | Incidente #2 en [ISSUES.md#L77](./ISSUES.md#L77) hace referencia a `dashboard/page.tsx` y `user.company` de una intranet anterior. | `git rm -f ISSUES.md`. Las incidencias pasan a la tabla `incidents` en SQLite. |
| `SPEC.md` y `prompt_master.md` | Menciones repetidas a la antigua intranet (`create_intranet_prd`, `generate_supabase_rls_schema`, `RBAC`). | `git rm -f SPEC.md prompt_master.md` y reemplazar por documentación limpia de CTI Maestro. |
| `Dockerfile` (L30) y `src/tools/architecture_tool.py` (L8) | `carlos@ctisoluciones.com` y docstring `"e.g.: Deep Search, RBAC"`. | Cambiar a `dev@ctisoluciones.dev` y limpiar docstrings. |

---

### 9. Desarrollo de Agentes (Portables vía MCP Prompts + Subagentes)

En lugar de atar tus agentes a un solo editor, los definiremos en dos capas complementarias:
1. **Dentro del servidor VISION (`src/vision/prompts.py` con `@mcp.prompt`):** Prompts especializados que inyectan automáticamente el contexto del proyecto activo en SQLite y restringen qué tools debe invocar el modelo en cada fase.
2. **En `.agents/AGENTS.md`:** Reglas de enrutamiento para tu copiloto local.

| Agente | Fase que domina | Tools de VISION que orquesta | Entregable |
|---|---|---|---|
| **1. `agente_comercial`** | Prospecto, Estudio de Mercado, Cotización y Contrato | `record_competitor_quote`, `analyze_market_benchmark`, `create_client`, `generate_quote`, `generate_client_documents` | Propuesta PDF + Contrato + Anexo de Póliza |
| **2. `agente_descubrimiento`** | Reunión con cliente y levantamiento de activos | `get_client_listening_guide`, `brand_intake`, `audit_client_readiness_score`, `ingest_client_discovery` | Brief al 100 % + Nivel de activos A/B/C |
| **3. `agente_diseno_figma`** | Identidad visual, tokens y diseño en Figma | `generate_design_tokens_w3c`, `audit_theme_palette`, `check_wcag_accessibility` + **Figma MCP** | Tokens W3C + Variables Figma + Layout aprobado |
| **4. `agente_arquitecto_web`** | Especificación, diagramas y construcción Astro / Next.js | `create_landing_page_specification`, `generate_project_diagrams`, `export_tokens_to_stylesheet` + **Context7 MCP** | Sitio desplegado en `preview-<slug>.ctisoluciones.dev` |
| **5. `agente_qa_entrega`** | Auditoría pre-entrega y firma de acta | `audit_site_seo`, `measure_core_web_vitals`, `predeploy_gate`, `generate_client_documents(acta)` | Pase a producción + Acta de aceptación |
| **6. `agente_poliza_soporte`** | Operación anual, los 3 cambios/mes y renovación | `log_change_request`, `policy_status`, `policy_watch`, `generate_client_report` | Ticket de cambio (`N/3`) + Reporte de renovación |
| **7. `cti_maestro` (Orquestador)** | Guía paso a paso diaria | `list_projects`, `use_project`, `project_next_step` | Te dice exactamente qué toca hacer hoy en cada cliente |

- **Frontera limpia con tu MCP `jarvis`:** `Jarvis` queda como tu orquestador personal (aprendizaje, inglés, ideas de contenido en video, git personal), mientras que **`VISION` (`CTI Maestro`)** es exclusivamente el motor de clientes, proyectos web y pólizas de **CTI Soluciones**.

---

### 10. Desarrollo de Skills (Procedimientos de Agencia)

Las skills en `.agents/skills/` definen el **paso a paso operativo** que sigue el agente al invocar las tools de VISION:

| Skill | Estado | Propósito en el nuevo flujo de CTI Soluciones |
|---|---|---|
| `iniciar_proyecto` | **[MODIFY]** Rehacer | Da de alta al cliente (`create_client`), crea el proyecto (`create_project`), clasifica sus activos (`brand_intake`: Nivel A/B/C) e invoca `project_next_step`. |
| `web_discovery` | **[MODIFY]** Actualizar | Entrevista de negocio + checklist de activos existentes (logo, PPT, folletos) hasta lograr `readiness_score == 100%`. |
| `diseno_figma_tokens` | **[NEW]** Reemplaza a `diseno_ux_consultor` | Extrae paleta de los activos del cliente, valida WCAG 2.2 AA, genera tokens W3C DTCG, sincroniza con Figma MCP y prepara la revisión de diseño con el cliente. |
| `desarrollador_astro_nextjs` | **[MODIFY]** Evoluciona `desarrollador_web` | Traduce el diseño aprobado en Figma + tokens `@theme` de Tailwind v4 a componentes Astro (por defecto para landings/corporativos) o Next.js (webapps), y publica en `preview-<slug>.ctisoluciones.dev`. |
| `comercial_cotizador_contratos` | **[NEW]** | Genera cotización escalonada según Nivel A/B/C, diagramas del proyecto para el cliente, contrato de servicios, anexo de póliza y acta de entrega. |
| `estudio_mercado` | **[NEW]** | Guía tus llamadas de mystery shopping con el guion de 7 preguntas, registra competidores en VISION y genera tu tabla comparativa de precios. |
| `operacion_poliza` | **[NEW]** | Procesa correos de `soporte@ctisoluciones.dev`, verifica límite de 3 cambios de texto de ≤30 min, aplica el cambio en el repo del cliente y emite el reporte de póliza. |

---

## User Review Required

> [!CAUTION]
> **Reescritura de historial Git (`vision_memory.db` y `logs/vision.log`):**
> `vision_memory.db` y `logs/vision.log` están presentes en 11 commits pasados del repositorio `github.com/carlosgomezc7/vision`. Quitarlos con `git rm --cached` los elimina del commit actual en adelante, pero para borrarlos de commits pasados se requiere ejecutar `git filter-repo` y `git push --force`. Confirma en **Q1** si deseas purgar también el historial pasado.

> [!WARNING]
> **Eliminación de archivos legados del repositorio:**
> Se eliminarán del árbol de trabajo `src/auto_commit.py`, `src/tools/system_info.py`, `.github/workflows/backup_sync.yml`, `ISSUES.md`, `SPEC.md`, `prompt_master.md` y `src/future/README.md`, y se dejará de trackear `vision_memory.db` y `logs/vision.log`.

---

## Open Questions

> [!IMPORTANT]
> Respóndeme estas preguntas (puedes hacerlo de forma breve por número, ej. *"1: privado y sí purgar, 2: prueba..."*) para cerrar el plan y pasar a programar:

**Repositorio, Seguridad y Datos Actuales**
1. **¿El repo `github.com/carlosgomezc7/vision` es privado o público?** ¿Autorizas purgar el historial de Git (`git filter-repo`) para borrar rastros pasados de `vision_memory.db`, `logs/vision.log` y el correo `.com`?
2. **¿*Café Cabús* es un cliente real cuyos datos debo respaldar/migrar a tu base de datos local privada (fuera de git), o fue solo una prueba y puedo descartarlo?**
3. **¿Quieres mantener el repo en `carlosgomezc7/vision` o planeas moverlo a una organización `github.com/ctisoluciones/vision`?**

**Negocio, Póliza y Estudio de Mercado**
4. **Regla de los 3 cambios de texto en la póliza:** ¿Prefieres que sean **hasta 30 minutos por cada uno de los 3 cambios** (máx. 1.5 h al mes) o **30 minutos en total al mes repartidos en hasta 3 solicitudes**?
5. **Ciudad / Región y Facturación:** ¿En qué ciudad/estado de México estás enfocado principalmente (para calibrar el estudio de mercado y jurisdicción del contrato) y bajo qué esquema operas o planeas facturar (Persona Física RESICO / Actividad Empresarial o Persona Moral)?
6. **Titularidad del dominio del cliente:** ¿Dejamos establecido en el contrato que el dominio del cliente es propiedad del cliente (administrado técnicamente en tu Cloudflare mientras su póliza esté activa y transferible sin costo si algún día no renueva)?
7. **Catálogo inicial de paquetes (100 % Astro):** ¿Te parece bien estructurar el cotizador con 2 paquetes base (*Landing Page Astro* y *Sitio Corporativo Astro 5–8 secciones*) + los 3 niveles de activos de marca (*Nivel A: tiene manual*, *Nivel B: solo logo/PPT*, *Nivel C: desde cero*) + los 3 niveles de integración con WhatsApp (*Nivel 1: enlace inteligente `wa.me` incluido*, *Nivel 2: alerta instantánea al WhatsApp del dueño vía Cloudflare Pages Function*, *Nivel 3: auto-respuesta WhatsApp + Google Sheets/CRM*) + *Póliza Anual*?

**Diseño, Agentes e Infraestructura**
8. **Figma:** ¿Ya cuentas con licencia de Figma Professional (para habilitar el servidor oficial Figma MCP `https://mcp.figma.com/mcp`), o empezamos permitiendo también carga de capturas/variables exportadas desde Figma Free mientras contratas el asiento Pro?
9. **Frontera Jarvis vs VISION y Skills vendorizadas:** ¿Confirmas que `Jarvis` queda para tu productividad personal y `VISION` como motor exclusivo de la agencia CTI Soluciones? ¿Movemos las skills pesadas de terceros (`.agents/skills/ui-ux-pro-max`, `ui-styling`, etc. ~10 MB) a tus skills globales `~/.gemini/config/skills/` para dejar el repo `vision` ultraligero?
10. **Infraestructura y Alertas (`ctisoluciones.dev` + VPS):** ¿Ya registraste `ctisoluciones.dev` en Cloudflare y tienes ya un VPS contratado, o quieres que primero dejemos `VISION` funcionando al 100 % en local + Docker Compose listo para cuando levantes el VPS en Hetzner? ¿Prefieres alertas de caída por **Telegram** o por **correo**?

**Orden de Ejecución Inmediata**
11. **¿Qué bloque quieres que ejecute primero en código tras tu aprobación?**
    - **Opción A (Recomendada):** Ejecutar **Fase 0 (Limpieza total de rastros y seguridad)** + **Fase 1 (Núcleo SQLite multi-cliente, `project_next_step`, `brand_intake`, cotizador/pólizas/estudio de mercado en DB y Docker listo)** + **actualización de Skills y Plantillas Comerciales/Contrato**.
    - **Opción B:** Ejecutar únicamente **Fase 0 + Fase 1 técnica** primero, y dejar plantillas legales/skills para una segunda pasada.

---

## Proposed Changes

### Componente 1: Higiene del Repositorio, Seguridad y Configuración Base (Fase 0)

#### [MODIFY] [.gitignore](./.gitignore)
- Bloquear cualquier base de datos, log o directorio de datos de clientes para que jamás vuelvan a subirse a Git:
```gitignore
.venv/
__pycache__/
*.pyc
.pytest_cache/
.ruff_cache/
.mypy_cache/
.env
.env.*
!.env.example
.DS_Store
*.db
*.db-wal
*.db-shm
logs/
data/
dist/
build/
*.egg-info/
```

#### [DELETE] Archivos con deuda técnica, rastros de otros proyectos o riesgo de fuga
- [src/auto_commit.py](./src/auto_commit.py)
- [src/tools/system_info.py](./src/tools/system_info.py)
- [tests/test_system_info.py](./tests/test_system_info.py)
- [.github/workflows/backup_sync.yml](./.github/workflows/backup_sync.yml)
- [ISSUES.md](./ISSUES.md)
- [SPEC.md](./SPEC.md)
- [prompt_master.md](./prompt_master.md)
- [src/future/README.md](./src/future/README.md)
- Des-trackear de Git: `git rm --cached vision_memory.db logs/vision.log`

#### [MODIFY] [.agents/mcp.json](./.agents/mcp.json) & [.agents/mcp_config.json](./.agents/mcp_config.json)
- Eliminar rutas absolutas `/home/carlosgomezc7/Projects/vision` y agregar la referencia opcional al servidor remoto de Figma MCP (`https://mcp.figma.com/mcp`) junto con Context7 (`https://mcp.context7.com/mcp`).

---

### Componente 2: Base de Datos SQLite Multi-Cliente y Migraciones Versionadas (Fase 1)

#### [NEW] `src/vision/db/migrations/0001_cti_maestro_schema.sql`
Esquema relacional completo con aislamiento estricto por `client_id` y `project_id`, soporte para pólizas anuales (con control de los 3 cambios mensuales y correos autorizados), cotizaciones con nivel de activos (A/B/C), estudio de mercado (`competitors`) y FTS5 sincronizado por triggers en español:

```sql
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_migrations (
  version INTEGER PRIMARY KEY,
  applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

-- 1. Padrón Maestro de Clientes (vive solo en la DB, nunca en Git)
CREATE TABLE clients (
  id TEXT PRIMARY KEY,                          -- ULID / UUID
  slug TEXT NOT NULL UNIQUE,                    -- ej. 'acero-del-norte'
  legal_name TEXT NOT NULL,
  trade_name TEXT NOT NULL,
  sector TEXT NOT NULL DEFAULT 'General',
  city TEXT,
  primary_contact_name TEXT,
  primary_contact_email TEXT,
  primary_contact_phone TEXT,
  asset_tier TEXT NOT NULL DEFAULT 'B' CHECK (asset_tier IN ('A','B','C')),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  archived_at TEXT
);

-- 2. Proyectos por Cliente (100% Astro + Cloudflare Pages)
CREATE TABLE projects (
  id TEXT PRIMARY KEY,
  client_id TEXT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
  slug TEXT NOT NULL,                           -- ej. 'sitio-corporativo-2026'
  name TEXT NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('landing','corporate')),
  stack TEXT NOT NULL DEFAULT 'astro' CHECK (stack IN ('astro')),
  whatsapp_tier TEXT NOT NULL DEFAULT 'wa_link'
                CHECK (whatsapp_tier IN ('wa_link','api_owner_alert','api_crm_automation')),
  hosting_target TEXT NOT NULL DEFAULT 'cloudflare-pages'
                 CHECK (hosting_target IN ('cloudflare-pages')),
  stage TEXT NOT NULL DEFAULT 'prospecto'
        CHECK (stage IN (
          'prospecto','cotizado','contratado','descubrimiento',
          'diseno_figma','construccion','qa','entregado','poliza_activa','cerrado'
        )),
  figma_url TEXT,
  preview_url TEXT,                             -- https://preview-<slug>.ctisoluciones.dev
  prod_url TEXT,                                -- https://dominio-cliente.com
  repo_url TEXT,                                -- https://github.com/ctisoluciones/cli-<slug>-web
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  UNIQUE (client_id, slug)
);

-- 3. Artefactos Versionados por Proyecto (discovery, readiness, brand_intake, tokens, spec, diagrams, contract)
CREATE TABLE artifacts (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  kind TEXT NOT NULL CHECK (kind IN (
    'discovery','readiness','brand_intake','tokens','spec','diagrams','contract','signoff','note'
  )),
  version INTEGER NOT NULL,
  payload TEXT NOT NULL CHECK (json_valid(payload)),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  UNIQUE (project_id, kind, version)
);

-- 4. Auditorías Técnicas Medibles (WCAG, SEO, Core Web Vitals, Pre-Deploy, Uptime/SSL)
CREATE TABLE audits (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  kind TEXT NOT NULL CHECK (kind IN ('wcag','seo','cwv','predeploy','uptime','ssl')),
  target_url TEXT,
  score REAL,
  passed INTEGER NOT NULL CHECK (passed IN (0,1)),
  result TEXT NOT NULL CHECK (json_valid(result)),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
CREATE INDEX ix_audits_project_kind ON audits(project_id, kind, created_at DESC);

-- 5. Cotizaciones (con ajuste automático por Nivel de Activos A/B/C y Nivel de WhatsApp)
CREATE TABLE quotes (
  id TEXT PRIMARY KEY,
  client_id TEXT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
  project_id TEXT REFERENCES projects(id) ON DELETE SET NULL,
  package TEXT NOT NULL CHECK (package IN ('landing','corporate')),
  asset_tier TEXT NOT NULL CHECK (asset_tier IN ('A','B','C')),
  whatsapp_tier TEXT NOT NULL DEFAULT 'wa_link'
                CHECK (whatsapp_tier IN ('wa_link','api_owner_alert','api_crm_automation')),
  line_items TEXT NOT NULL CHECK (json_valid(line_items)),
  subtotal_mxn REAL NOT NULL,
  annual_policy_mxn REAL NOT NULL,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','sent','accepted','rejected')),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

-- 6. Pólizas Anuales y Control de los 3 Cambios de Texto Mensuales por Correo
CREATE TABLE policies (
  id TEXT PRIMARY KEY,
  client_id TEXT NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  plan TEXT NOT NULL DEFAULT 'esencial' CHECK (plan IN ('esencial','pro')),
  starts_on TEXT NOT NULL,
  ends_on TEXT NOT NULL,
  monthly_text_changes_limit INTEGER NOT NULL DEFAULT 3,
  max_minutes_per_change INTEGER NOT NULL DEFAULT 30,
  support_email TEXT NOT NULL DEFAULT 'soporte@ctisoluciones.dev',
  annual_fee_mxn REAL NOT NULL,
  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','expiring','expired','cancelled'))
);

CREATE TABLE policy_contacts (
  policy_id TEXT NOT NULL REFERENCES policies(id) ON DELETE CASCADE,
  email TEXT NOT NULL,
  PRIMARY KEY (policy_id, email)
);

CREATE TABLE change_requests (
  id TEXT PRIMARY KEY,
  policy_id TEXT NOT NULL REFERENCES policies(id) ON DELETE CASCADE,
  project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  period TEXT NOT NULL,                         -- 'YYYY-MM' para conteo mensual (máx 3)
  requester_email TEXT NOT NULL,
  subject TEXT NOT NULL,
  body TEXT NOT NULL,
  kind TEXT NOT NULL DEFAULT 'text' CHECK (kind IN ('text','out_of_scope')),
  estimated_minutes INTEGER NOT NULL DEFAULT 15,
  minutes_spent INTEGER,
  status TEXT NOT NULL DEFAULT 'received'
         CHECK (status IN ('received','in_progress','done','rejected_quota','quoted_extra')),
  commit_sha TEXT,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  resolved_at TEXT
);
CREATE INDEX ix_cr_policy_period ON change_requests(policy_id, period);

-- 7. Estudio de Mercado (Mystery Shopping de Competidores — separado de clientes)
CREATE TABLE competitors (
  id TEXT PRIMARY KEY,
  agency_name TEXT NOT NULL,
  city TEXT NOT NULL,
  segment TEXT NOT NULL CHECK (segment IN ('local','nacional','freelance','low_cost')),
  contact_channel TEXT,
  landing_price_mxn REAL,
  corporate_price_mxn REAL,
  annual_policy_mxn REAL,
  included_changes_per_month INTEGER,
  delivery_days INTEGER,
  revisions_included INTEGER,
  tech_stack TEXT,                              -- 'wordpress','wix','custom_code', etc.
  uses_figma INTEGER CHECK (uses_figma IN (0,1)),
  client_owns_domain INTEGER CHECK (client_owns_domain IN (0,1)),
  sales_attention_score INTEGER CHECK (sales_attention_score BETWEEN 1 AND 5),
  notes TEXT,
  surveyed_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

-- 8. Base de Conocimiento (Seeds globales de CTI + Notas aisladas por project_id)
CREATE TABLE knowledge (
  id TEXT PRIMARY KEY,                          -- 'seed:<filename>' o 'note:<ulid>'
  project_id TEXT REFERENCES projects(id) ON DELETE CASCADE, -- NULL = conocimiento global de CTI
  category TEXT NOT NULL,
  title TEXT NOT NULL,
  body TEXT NOT NULL,
  source_hash TEXT NOT NULL,                    -- SHA-256 determinista
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

CREATE VIRTUAL TABLE knowledge_fts USING fts5(
  title,
  body,
  content='knowledge',
  content_rowid='rowid',
  tokenize = 'unicode61 remove_diacritics 2'
);

CREATE TRIGGER knowledge_ai AFTER INSERT ON knowledge BEGIN
  INSERT INTO knowledge_fts(rowid, title, body) VALUES (new.rowid, new.title, new.body);
END;
CREATE TRIGGER knowledge_ad AFTER DELETE ON knowledge BEGIN
  INSERT INTO knowledge_fts(knowledge_fts, rowid, title, body) VALUES ('delete', old.rowid, old.title, old.body);
END;
CREATE TRIGGER knowledge_au AFTER UPDATE ON knowledge BEGIN
  INSERT INTO knowledge_fts(knowledge_fts, rowid, title, body) VALUES ('delete', old.rowid, old.title, old.body);
  INSERT INTO knowledge_fts(rowid, title, body) VALUES (new.rowid, new.title, new.body);
END;

-- 9. Incidencias por Proyecto
CREATE TABLE incidents (
  id TEXT PRIMARY KEY,
  project_id TEXT REFERENCES projects(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  category TEXT NOT NULL,
  severity TEXT NOT NULL DEFAULT 'medium' CHECK (severity IN ('low','medium','high','critical')),
  description TEXT NOT NULL,
  solution TEXT,
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','in_progress','resolved')),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
```

---

### Componente 3: Paquete Python `src/` y Catálogo de Tools MCP de "CTI Maestro"

#### [MODIFY] [src/config.py](./src/config.py) & [src/memory/vector_store.py](./src/memory/vector_store.py) & [src/memory/seeder.py](./src/memory/seeder.py)
- Configurar `VISION_BASE_DOMAIN = os.getenv("VISION_BASE_DOMAIN", "ctisoluciones.dev")`, `VISION_PREVIEW_PREFIX = "preview-"` y `VISION_SUPPORT_EMAIL = "soporte@ctisoluciones.dev"`.
- Ejecutar migraciones SQL automáticamente al iniciar la conexión (`PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON;`).
- En `seeder.py`: calcular `hashlib.sha256(content.encode()).hexdigest()`, actualizar solo seeds que cambiaron y **eliminar de `knowledge` cualquier seed cuyo archivo `.md` haya sido borrado de `src/seed_data/`** (eliminando para siempre el bug de seeds huérfanos en FTS5).
- En las búsquedas de memoria (`query_memory`): exigir filtro obligatorio `(k.project_id IS NULL OR k.project_id = :active_project_id)` para que **jamás se mezclen datos entre dos clientes**.

#### [MODIFY] [src/main.py](./src/main.py) y Módulos de Tools en `src/tools/`
- Reemplazar `_safe_tool_call` (que devolvía strings `"⚠️ ..."`) por excepciones `ToolError` de FastMCP (`isError=True`) y entradas/salidas validadas con Pydantic.
- Soportar arranque dual por CLI/variables de entorno: `stdio` para uso local y `streamable-http` (puerto `8000`) para Coolify en `vision.ctisoluciones.dev`.
- **Catálogo organizado de Tools MCP en `VISION`:**
  1. **Gestión Multi-Cliente y Guía Paso a Paso (`src/tools/projects_tool.py` [NEW]):**
     - `create_client`, `list_clients`, `create_project`, `use_project`, `list_projects`.
     - **`project_next_step(project_slug)`**: evalúa el estado real en la base de datos (si ya tiene cotización, contrato, brief al 100 %, activos de marca, tokens WCAG, URL de Figma, spec, auditorías y acta) y te devuelve: **etapa actual**, **qué falta exactamente**, **qué tool MCP o skill ejecutar ahora mismo** y **qué pedirle al cliente**.
  2. **Comercial, Estudio de Mercado, Contratos y Diagramas (`src/tools/commercial_tool.py` [NEW]):**
     - `record_competitor_quote` y `analyze_market_benchmark` (estudio de mercado mystery shopping).
     - `generate_quote` (calcula precio según paquete + Nivel de activos A/B/C + póliza anual).
     - `generate_project_diagrams` (genera diagramas Mermaid listos para el cliente: sitemap, flujo de conversión, arquitectura Cloudflare/Coolify; o UML para webapps).
     - `generate_client_documents` (genera borrador personalizado de Propuesta, Contrato de Desarrollo, Anexo de Póliza Anual, Aviso de Privacidad y Acta de Entrega).
  3. **Descubrimiento, Activos de Marca y Figma (`src/tools/discovery_ingest.py` [MODIFY], `src/tools/ux_design_tool.py` [MODIFY], `src/tools/tokens_exporter.py` [MODIFY]):**
     - `get_client_listening_guide`, `audit_client_readiness_score`, `ingest_client_discovery` (todos guardando en `artifacts` bajo el `project_id` activo).
     - **`brand_intake(project_slug, assets_inventory, primary_hex_candidates)` [NEW]**: clasifica al cliente en Nivel A, B o C, valida sus colores contra WCAG 2.2 AA y sugiere ajustes accesibles.
     - `generate_design_tokens_w3c` (con validación estricta de HEX, nombre real del cliente y estructura exportable a Variables de Figma) y `export_tokens_to_stylesheet` (actualizado a **Tailwind CSS v4 `@theme {}`** y CSS Custom Properties).
  4. **Especificación 100 % Astro + WhatsApp Edge (`src/tools/project_specs.py` [MODIFY] y `src/seed_data/03,04,09,10` [MODIFY]):**
     - `create_landing_page_specification`: migrado al **100 % a Astro 5 + Tailwind CSS v4 (`src/layouts/BaseLayout.astro`, `src/pages/index.astro`, `src/components/landing/*.astro`, `src/components/landing/WhatsAppCTA.astro`)** desplegado en **Cloudflare Pages** (`https://preview-<slug>.ctisoluciones.dev`), con opción de incluir `functions/api/lead.ts` (Cloudflare Pages Function) cuando el cliente contrate WhatsApp Nivel 2 o Nivel 3.
     - Actualizar `src/seed_data/03_modular_landing_architecture.md`, `04_frontend_modern_stack.md`, `09_performance_budget_core_web_vitals.md` y `10_hosting_deployment_vercel_aws.md` para erradicar Next.js/Vercel/AWS y documentar la arquitectura **Astro + Tailwind v4 + Cloudflare Pages + WhatsApp Cloud API**.
  5. **Pólizas Anuales y Regla de 3 Cambios/Mes (`src/tools/policy_tool.py` [NEW]):**
     - `register_annual_policy(project_slug, authorized_emails, plan, starts_on)`.
     - `log_change_request(project_slug, requester_email, subject, body, kind, estimated_minutes)`: valida remitente autorizado, verifica que sea cambio de texto `<= 30 min`, controla el contador mensual `1/3..3/3` y rechaza o cotiza el 4º cambio.
     - `get_policy_status_report(project_slug, period)`: genera el resumen ejecutivo de la póliza y la vista de progreso para el portal del cliente.

---

### Componente 4: Plantillas Comerciales, Legales, Agentes y Skills

#### [NEW] `templates/comercial_y_legal/`
- `contrato_prestacion_servicios_web.md`: Contrato maestro de desarrollo web + cláusula de propiedad intelectual, límite de 2 rondas de diseño en Figma y pagos 50/50.
- `anexo_poliza_anual.md`: Términos de la póliza anual (hosting, dominio, SSL, monitoreo y regla de 3 cambios mensuales de texto ≤30 min vía `soporte@ctisoluciones.dev`).
- `acta_entrega_conformidad.md`: Formato de sign-off tras aprobar `preview-<slug>.ctisoluciones.dev`.
- `guion_estudio_mercado.md`: Guion de 7 preguntas para mystery shopping telefónico/WhatsApp.

#### [MODIFY] [templates/client_discovery_template.json](./templates/client_discovery_template.json) & [templates/guia_reunion_cliente.md](./templates/guia_reunion_cliente.md)
- Añadir bloque `activos_existentes_y_figma` (nivel A/B/C: logo vectorial, presentación PDF/PPT, folletos, URL de archivo Figma) y configuración de póliza anual (correos autorizados para solicitar los 3 cambios mensuales).

#### [MODIFY] [.agents/AGENTS.md](./.agents/AGENTS.md) y `.agents/skills/`
- Actualizar `AGENTS.md` con la arquitectura de **CTI Maestro** en `ctisoluciones.dev`, stack Astro + Tailwind v4 por defecto, flujo Figma-first, aislamiento multi-cliente y los 7 roles de agente.
- Actualizar las skills `iniciar_proyecto`, `web_discovery`, `desarrollador_web`, `diseno_ux_consultor` y añadir `comercial_cotizador_contratos`, `estudio_mercado` y `operacion_poliza`.

---

### Componente 5: Docker, Coolify y CI/CD

#### [MODIFY] [Dockerfile](./Dockerfile) & [NEW] `compose.yaml`
- Cambiar `LABEL maintainer` a `"CTI Soluciones <dev@ctisoluciones.dev>"`.
- Añadir `ENV VISION_DATA_DIR=/app/data`, crear usuario sin privilegios `vision` (`UID 10001`), eliminar `gcc`/`g++`/`git` y usar un healthcheck real que verifique la integridad de SQLite y del servidor.
- Incluir `compose.yaml` listo para Coolify o ejecución local con volumen persistente `vision_data:/app/data`.

#### [MODIFY] [.github/workflows/docker-build.yml](./.github/workflows/docker-build.yml)
- Añadir un job `test` obligatorio que ejecute `pytest -v` antes de permitir el build y push de la imagen Docker a GHCR.

---

## Verification Plan

### Automated Tests
```bash
# 1. Suite completa (unitarios + aislamiento multi-cliente + pólizas + cotizador + migraciones)
/home/carlosgomezc7/Projects/vision/.venv/bin/pytest tests/ -v

# 2. Verificar que CERO archivos de clientes, DB, logs, intranet o dominio .com ajeno queden en el repo
! git grep -n -i -E "cab[uú]s|intranet|supabase|ctisoluciones\.com" -- 'src/' 'templates/' 'tests/' 'Dockerfile' 'README.md' '.agents/AGENTS.md'

# 3. Verificar que vision_memory.db y logs/vision.log ya no estén trackeados por Git
test -z "$(git ls-files vision_memory.db logs/vision.log)"
```

Casos de prueba automatizados obligatorios en `tests/`:
1. **Aislamiento (`tests/test_multi_client_isolation.py`):** Crear `Cliente A` y `Cliente B`, ingestar briefs y notas en ambos, y comprobar que `query_vision_memory` con `Cliente A` activo jamás devuelve textos de `Cliente B`.
2. **Póliza y Cuota de 3 Cambios (`tests/test_policy_and_changes.py`):**
   - Remitente no autorizado → rechazado.
   - Cambios 1, 2 y 3 de texto (`<= 30 min`) en el mismo mes → aceptados (`1/3`, `2/3`, `3/3`).
   - 4º cambio en el mismo mes o cambio de diseño (`> 30 min` / `out_of_scope`) → marcado como `rejected_quota` / `quoted_extra`.
3. **Máquina de estados (`tests/test_project_lifecycle.py`):** Verificar que `project_next_step` guíe paso a paso desde `prospecto` hasta `poliza_activa`.
4. **Seeds sin huérfanos (`tests/test_vector_store.py`):** Verificar que si un seed se elimina, desaparece tanto de `knowledge` como de `knowledge_fts`.

### Manual Verification
1. Iniciar `VISION` y ejecutar el flujo completo con el **Proyecto #0 (`ctisoluciones.dev`)**:
   `create_client("cti-soluciones")` → `create_project("sitio-agencia", stack="astro")` → `project_next_step("sitio-agencia")` → `brand_intake` → `generate_quote` → `generate_project_diagrams` → `generate_client_documents`.
2. Confirmar que `git status` permanece **100 % limpio** después de crear clientes, proyectos, cotizaciones y pólizas (toda la información vive en la base de datos fuera de Git).
