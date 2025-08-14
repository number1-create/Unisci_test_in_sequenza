import io
from flask import Flask, render_template, request, send_file, flash

# Inizializza l'applicazione Flask
app = Flask(__name__)
# Chiave segreta per i messaggi di errore (flash)
app.secret_key = 'unaltra-chiave-segreta-molto-sicura'

@app.route('/', methods=['GET'])
def index():
    """Mostra la pagina principale con il form di upload."""
    return render_template('index.html')

@app.route('/unisci', methods=['POST'])
def unisci_file():
    """
    Questa funzione viene eseguita quando l'utente invia il form.
    Prende i file caricati, li unisce e restituisce il file finale.
    """
    # 1. Controlla che siano stati caricati dei file.
    # request.files.getlist() è fondamentale per gestire l'upload multiplo.
    uploaded_files = request.files.getlist("source_files")
    
    if not uploaded_files or uploaded_files[0].filename == '':
        flash('Nessun file selezionato. Per favore, carica uno o più file .txt.', 'error')
        return render_template('index.html')

    # 2. Prendi il nome del file di output dal form.
    output_filename = request.form.get('output_filename', 'compendio_unito.txt')

    # Contenitore per il testo finale
    final_content_parts = []
    
    # 3. Ordina i file per nome per garantire un ordine consistente.
    uploaded_files.sort(key=lambda f: f.filename)

    # 4. Itera su ogni file caricato per processarlo.
    for index, file in enumerate(uploaded_files, start=1):
        
        # Leggi il contenuto del file come testo
        content_bytes = file.stream.read()
        lines = content_bytes.decode('utf-8').splitlines(keepends=True)

        # Aggiungi l'intestazione personalizzata
        final_content_parts.append(f"Full length Test {index}\n\n")

        # Aggiungi il contenuto del file saltando le prime due righe
        if len(lines) > 2:
            final_content_parts.extend(lines[2:])
        
        # Aggiungi una separazione per il prossimo test
        final_content_parts.append("\n\n")

    # 5. Unisci tutte le parti in un'unica stringa di testo.
    final_text = "".join(final_content_parts)

    # 6. Prepara il file per il download in memoria, senza salvarlo sul server.
    buffer = io.BytesIO()
    buffer.write(final_text.encode('utf-8'))
    buffer.seek(0) # Torna all'inizio del buffer per la lettura

    # 7. Invia il file generato all'utente.
    return send_file(
        buffer,
        download_name=output_filename,
        as_attachment=True,
        mimetype='text/plain'
    )