# Plantilla: Suite `node --test` (WCAG + Higiene de Marca + API)

Scripts en `package.json`:
```json
{
  "scripts": {
    "typecheck": "astro check",
    "test": "node --test tests/*.test.mjs",
    "check:fast": "npm run typecheck && npm run test",
    "check:full": "npm run typecheck && npm run test && npm run build"
  }
}
```

## Aserciones Mínimas Obligatorias
1. **Contraste WCAG 2.2 AA (`tests/catalog-and-tokens.test.mjs`):**
   - Leer `src/styles/tokens.json` y calcular luminancia relativa + ratio de contraste exacto (`>= 4.5`) para combinaciones texto/fondo y texto/CTA.
2. **Modularidad y SSOT:**
   - Verificar que `src/pages/index.astro` tenga `<= 30` líneas.
   - Verificar que los componentes importen `CONTACT_INFO` desde `src/data/catalog.ts` y NO contengan teléfonos ni correos hardcodeados.
   - Verificar que ningún archivo en `src/` o `functions/` contenga correos internos/directivos ni dominios/teléfonos heredados.
3. **Activos y Rutas de Producción:**
   - Verificar existencia de `public/og-image.png`, `public/favicon.ico`, `public/_headers`, `public/robots.txt`, `public/sitemap.xml`, `src/pages/aviso-de-privacidad/index.astro` y `functions/api/contacto.ts`.
4. **Resiliencia de API (`tests/contacto-api.test.mjs`):**
   - Probar conversión de zona horaria (invierno, verano DST y medianoche `00`, nunca `24`).
   - Mockear `globalThis.fetch` para confirmar `delivered: "whatsapp_fallback"` cuando el CRM responde HTTP 200 `{ ok: false }` o HTML no-JSON.
