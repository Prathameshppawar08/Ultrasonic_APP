from fastapi import FastAPI, UploadFile, Form
from fastapi.staticfiles import StaticFiles
import shutil
import os
from datetime import datetime
from backend.services.scan_processor import process_scan

app = FastAPI()

# Mount static folder so we can serve generated images via URLs
app.mount("/output", StaticFiles(directory="data/output"), name="output")

@app.get("/")
def home():
    return {"message": "Ultrasonic App Backend Running"}

from fastapi import FastAPI, UploadFile, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import shutil
import os
from datetime import datetime
from backend.services.scan_processor import process_scan

app = FastAPI()

# Serve static files (outputs)
app.mount("/output", StaticFiles(directory="data/output"), name="output")

# Templates
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("upload.html", {"request": request})

@app.post("/process-scan")
async def process_scan_api(file: UploadFile, threshold: float = Form(2.0)):
    # Save uploaded file in input folder
    input_path = f"data/input/{file.filename}"
    os.makedirs("data/input", exist_ok=True)
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Create unique timestamped output folder
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_dir = os.path.join("data", "output", timestamp)
    os.makedirs(output_dir, exist_ok=True)

    # Process scan
    output_files = process_scan(input_path, threshold, output_dir=output_dir)

    # Convert file paths into URLs
    output_urls = [f"/output/{timestamp}/{os.path.basename(f)}" for f in output_files]

    # Return as simple HTML page with links
    links = "<br>".join([f'<a href="{url}" target="_blank">{url}</a>' for url in output_urls])
    return HTMLResponse(f"""
        <h2>Processing done ✅</h2>
        <p>Results saved in: <b>{output_dir}</b></p>
        <h3>Generated Slices:</h3>
        {links}
        <br><br>
        <a href="/">Go Back</a>
    """)
