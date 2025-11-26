# Antigravity Smart Browser
Un navegador web inteligente potenciado por IA local.

## Características
- **Navegación Web**: Basada en Chromium (vía PyQtWebEngine).
- **Asistente IA Local**:
  - Resumen de páginas.
  - Análisis de sentimiento.
  - Respuestas a preguntas sobre el contenido (QA).
  - Sugerencias de búsqueda.
  - Categorización automática de historial.
- **Privacidad**: Todo el procesamiento de IA se realiza localmente en tu dispositivo.

## Instalación

1. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```

2. Ejecutar el navegador:
   ```bash
   python main.py
   ```

## Nota sobre la Primera Ejecución
La primera vez que uses una función de IA (Resumen, Chat, etc.), el sistema descargará los modelos necesarios de Hugging Face. Esto puede tardar unos minutos dependiendo de tu conexión. Las ejecuciones posteriores serán instantáneas y offline.

## Modelos Usados
- Resumen: `sshleifer/distilbart-cnn-12-6`
- Sentimiento: `distilbert-base-uncased-finetuned-sst-2-english`
- QA: `deepset/roberta-base-squad2`
- Categorización: `facebook/bart-large-mnli`
- Chat (Generativo): `microsoft/DialoGPT-medium` (opcional)
