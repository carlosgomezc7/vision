# Reporte de Descubrimiento CRO — [Nombre del Cliente]

**Fecha:** [YYYY-MM-DD] | **Agente:** `web-discovery-v2` | **Contacto:** [Nombre / Email]

## 1. Resumen Ejecutivo CRO
[Objetivo único (1 CTA), propuesta de valor, fuente de tráfico y 3 objeciones clave.]

## 2. Kit Mínimo de Recursos
- [ ] Logo SVG o PNG sin fondo
- [ ] Paleta de marca (primario + acento CTA)
- [ ] Fotos reales del negocio/servicio
- [ ] Testimonios/reseñas verificables
- [ ] WhatsApp con mensaje prellenado o correo receptor
- [ ] Aviso de Privacidad

## 3. Matriz de Requerimientos
| Módulo | Campo | Valor | Certeza |
| :--- | :--- | :--- | :--- |
| Negocio | Nombre / CTA único | ... | `reported` |
| CRO | Tráfico / 3 Objeciones | ... | `reported` |
| Infraestructura | Dominio / Correos activos | ... | `reported` |

## 4. Payload JSON (MCP-Ready)
```json
{ "...": "validado contra references/discovery_schema.json" }
```

## 5. Siguiente Paso en VISION MCP
1. Ejecutar `audit_client_readiness_score(payload)` e `ingest_client_discovery(payload)`.
2. Si faltan recursos del Kit Mínimo, enviar checklist al cliente antes de pasar a Fase 2.
