-- Detector SEO con el Planificador de Google Ads (2/12/2026): volumen real de cada tema y tipo de página
alter table seo_temas add column if not exists volumen_detalle jsonb, add column if not exists volumen_actualizado date;
comment on column seo_temas.volumen_mensual is 'Búsquedas al mes en España de todas las consultas del tema (sin contar dos veces las variantes que Google agrupa). La pone cada lunes el detector de n8n con el Planificador de Google Ads.';
comment on column seo_temas.volumen_detalle is 'Detalle del Planificador: principal (volumen de la consulta principal), por_consulta [{consulta, volumen, competencia}], meses [{mes, busquedas}] de los últimos 12 meses y tendencia (últimos 3 meses frente a los 3 anteriores, en fracción).';
alter table seo_temas add column if not exists tipo_pagina text not null default 'guia' check (tipo_pagina in ('guia','marca','herramienta'));
comment on column seo_temas.tipo_pagina is 'Qué página responde el tema: guia (/guias/, la redacta la tarea semanal), marca (páginas de marca o modelo, tools/marcas.py) o herramienta (calculadoras). Las de marca y herramienta se proponen a Javi, no se redactan solas.';
