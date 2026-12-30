# Mapa de herramientas

Qué usar para cada tarea del canal. Usa solo las que estén conectadas en la sesión: si una falla o
no está, dilo y sigue con la alternativa. Ninguna publica por sí sola: cada envío lo decide el
creador.

## Por etapa

| Etapa | Herramienta principal | Para qué | Alternativa |
|---|---|---|---|
| Voz | Descript `transcribe_audio_video` | transcribir videos o audios del creador (acepta Drive) | Read AI (reuniones), Firecrawl `video-transcripts` (videos públicos) |
| Voz | Google Drive `create_file` / `read_file_content` | guardar y leer el perfil de voz y la ficha de marca | Notion |
| Ideas e investigación | `yt-viral` + Firecrawl (`firecrawl_search`, `firecrawl_scrape`) | qué funciona en el nicho, datos con fuente | Apify `rag-web-browser`, skill `deep-research` |
| Ideas | skill `watch-video` | "ver" un video de referencia (cuadros + transcripción) | Firecrawl `video-transcripts` |
| Guion | `yt-script` + `hookscore.py` + `vozcheck.py` | ganchos, guion por bloques, revisión de voz | skill `humanizer` para pulir el tono |
| Producción | `yt-produccion` | luz, audio, cámara, lista de planos | Google Calendar para agendar el rodaje |
| Edición | Descript `import_media`, `prompt_project_agent` (Agent Underlord) | Studio Sound, muletillas, retomas, Eye Contact, subtítulos, stock | `export_timeline` hacia Premiere, DaVinci Resolve o Final Cut |
| Edición | `deadair.py`, `chapters.py` | lista de cortes, capítulos válidos | |
| Clips | Descript `create_social_clips` | Shorts y Reels desde el video largo | `yt-shorts` para elegir momentos a mano |
| Animación | skill `motion-reel` | títulos cinéticos, explicaciones animadas, intro de logo | animaciones de texto de Descript |
| Miniatura y portadas | Canva `create-design`, `generate-image`, `export-design` | miniaturas, portadas, carruseles, banner | skill `canvas-design` |
| Marca | Canva `list-brand-kits` + skill `theme-factory` | paleta, tipografías, kit de marca | `contraste.py` para validar colores |
| Arte y fondos | skill `algorithmic-art`, Canva `generate-image` | fondos generativos, ilustraciones sin personas reales | |
| Presentaciones en pantalla | Gamma `generate` | láminas para grabar pantalla o como recurso visual | Canva presentación |
| Empaque | `yt-package` + `title.py` | título y texto de miniatura como pareja | |
| Búsqueda | `yt-seo` | descripción, etiquetas, consultas objetivo | |
| Instagram y redes | skill `marketing:content-creation`, `marketing:brand-review` | texto de Reel, carrusel, historias, LinkedIn | `yt-multiplataforma` |
| Comunidad | `yt-comment` | responder comentarios en la voz | conector de Instagram para mensajes (si está conectado) |
| Métricas | `yt-retention` + `retention.py` | dónde se va la audiencia | `yt-audit` para el canal completo |
| Planificación | `yt-plan` | semana o mes según horas reales | Notion (base de datos de contenidos), Google Calendar |

## Reglas de uso

- **Costo:** transcribir en Descript gasta minutos del saldo del creador; Firecrawl y Apify cobran
  por consulta. Transcribe solo lo necesario y avisa antes de procesos grandes.
- **Personas reales:** no generes con IA el rostro ni la voz de una persona real. Para la miniatura
  se usa una foto real que entregue el creador.
- **Música e imágenes:** solo con licencia (bibliotecas de YouTube, Descript o Canva).
- **Enlaces:** al usar Descript o Canva, entrega siempre el enlace del proyecto o diseño.
- **Privacidad:** el material del creador queda en sus cuentas; no lo subas a servicios que no use.
