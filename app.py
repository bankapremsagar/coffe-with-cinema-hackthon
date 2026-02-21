
from flask import Flask, render_template, request, session, jsonify, send_file
import requests
# Heavy optional imports (imported lazily in routes that need them)
from io import BytesIO

app = Flask(__name__)
app.secret_key = "super_secret_key_change_this"

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "granite4:micro"

def generate_with_ollama(prompt):
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "temperature": 0.7
        }
    )
    return response.json()["response"]

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/login', methods=['POST'])
def login():
    session['username'] = request.form['username']
    return jsonify({"status": "success"})

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return render_template("index.html")
    return render_template("dashboard.html", username=session['username'])

@app.route('/generate', methods=['POST'])
def generate():
    story = request.json['story']

    screenplay_prompt = f"Write a professional screenplay based on: {story}"
    character_prompt = f"Create detailed character profiles based on: {story}"
    sound_prompt = f"Create sound design suggestions based on: {story}"

    session['screenplay'] = generate_with_ollama(screenplay_prompt)
    session['characters'] = generate_with_ollama(character_prompt)
    session['sound'] = generate_with_ollama(sound_prompt)

    return jsonify({"status": "generated"})

@app.route('/content/<content_type>')
def content(content_type):
    return render_template(f"{content_type}.html", content=session.get(content_type))

@app.route('/download/txt/<content_type>')
def download_txt(content_type):
    content = session.get(content_type)
    buffer = BytesIO()
    buffer.write(content.encode())
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"{content_type}.txt", mimetype="text/plain")

@app.route('/download/pdf/<content_type>')
def download_pdf(content_type):
    content = session.get(content_type)
    buffer = BytesIO()
    try:
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
    except Exception:
        return jsonify({"error": "reportlab is not installed"}), 500

    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    for line in content.split("\n"):
        story.append(Paragraph(line, styles["Normal"]))
        story.append(Spacer(1, 0.2 * inch))
    doc.build(story)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"{content_type}.pdf", mimetype="application/pdf")

@app.route('/download/docx/<content_type>')
def download_docx(content_type):
    content = session.get(content_type)
    try:
        from docx import Document
    except Exception:
        return jsonify({"error": "python-docx is not installed"}), 500

    doc = Document()
    doc.add_heading("Coffee-with-Cinema", level=1)
    for line in content.split("\n"):
        doc.add_paragraph(line)
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"{content_type}.docx",
                     mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

if __name__ == '__main__':
    app.run(debug=True)
