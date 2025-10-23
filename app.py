from flask import Flask, render_template, request, jsonify
import PyPDF2
import os
from werkzeug.utils import secure_filename

# --- Configuration ---
# Set the folder where uploaded files will be stored
UPLOAD_FOLDER = "uploads"
# Allowed file extension for security
ALLOWED_EXT = {"pdf"}

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Ensure the upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if the file extension is allowed."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT

@app.route("/")
def index():
    """Renders the main index.html template."""
    # This route correctly serves the index.html file from the 'templates' folder,
    # and Flask handles the linkage of static files (like style.css) automatically.
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    """Handles PDF file upload, parsing, and returns text content."""
    
    # 1. Check if the 'pdf' field is in the request
    if "pdf" not in request.files:
        return jsonify({"error": "No file part"}), 400
        
    file = request.files["pdf"]
    
    # 2. Check if a file was selected
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400
        
    # 3. Validate file type and save
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(path)
        
        # 4. Attempt to read the PDF content
        try:
            reader = PyPDF2.PdfReader(path)
            pages = []
            for p in reader.pages:
                # Extract text, providing an empty string fallback
                text = p.extract_text() or ""
                pages.append(text)
                
            # Note: You commented this out, but it's good practice for cleanup
            # os.remove(path) 
            
            return jsonify({"pages": pages, "filename": filename})
            
        except Exception as e:
            # Handle potential errors during PDF parsing
            return jsonify({"error": f"Failed to read PDF: {e}"}), 500
            
    else:
        return jsonify({"error": "Only PDF files allowed"}), 400

if __name__ == "__main__":
    # Runs the Flask application on the local server in debug mode
    app.run(debug=True)
