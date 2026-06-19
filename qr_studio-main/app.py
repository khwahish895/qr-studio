from flask import Flask, request, jsonify, render_template_string, send_file
from flask_cors import CORS
import qrcode
import io
import base64
import os
from PIL import Image, ImageDraw, ImageOps

app = Flask(__name__)
CORS(app)

# ==========================================================
# FRONTEND: OPTIMIZED FOR SCANNING CLARITY
# ==========================================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QR Studio | High Efficiency</title>
    <link rel="icon" type="image/png" href="/favicon.png">
    <style>
        :root {
            --bg-body: #f3f4f6;
            --bg-card: #ffffff;
            --text-main: #111827;
            --text-sub: #6b7280;
            --primary: #2563eb;
            --primary-hover: #1d4ed8;
            --border: #e5e7eb;
            --radius: 12px;
            --shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
            --font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: var(--font-family);
            background-color: var(--bg-body);
            color: var(--text-main);
            min-height: 100vh;
            display: flex; justify-content: center; align-items: center;
            padding: 20px;
        }

        .container {
            display: grid; grid-template-columns: 1fr 1fr; gap: 40px;
            background: var(--bg-card); border-radius: 24px;
            box-shadow: var(--shadow); padding: 40px;
            max-width: 1000px; width: 100%; border: 1px solid var(--border);
        }

        .header-container { display: flex; align-items: center; gap: 15px; margin-bottom: 8px; }
        .header-logo { width: 48px; height: 48px; object-fit: contain; }
        h1 { font-size: 1.8rem; font-weight: 700; letter-spacing: -0.025em; margin: 0; }
        .subtitle { color: var(--text-sub); font-size: 0.95rem; margin-bottom: 2rem; }

        .form-section { display: flex; flex-direction: column; gap: 1.5rem; }
        .label { display: block; font-size: 0.875rem; font-weight: 600; margin-bottom: 0.5rem; }
        
        input[type="text"] {
            width: 100%; padding: 12px 16px; border: 1px solid var(--border);
            border-radius: var(--radius); font-size: 1rem; outline: none;
            transition: border-color 0.2s;
        }
        input[type="text"]:focus { border-color: var(--primary); }

        .upload-container {
            border: 2px dashed var(--border); border-radius: var(--radius);
            background: #f9fafb; padding: 20px; text-align: center;
            cursor: pointer; position: relative; min-height: 100px;
            display: flex; align-items: center; justify-content: center;
        }
        #logoInput { position: absolute; width: 100%; height: 100%; opacity: 0; cursor: pointer; }

        .color-row { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
        .color-control { display: flex; align-items: center; justify-content: space-between; padding: 8px 12px; border: 1px solid var(--border); border-radius: var(--radius); background: white; }
        input[type="color"] { border: none; width: 30px; height: 30px; cursor: pointer; background: none; }

        .btn-primary {
            width: 100%; padding: 14px; background: var(--primary); color: white;
            font-weight: 600; border: none; border-radius: var(--radius); cursor: pointer; transition: 0.2s;
        }
        .btn-primary:hover { background: var(--primary-hover); }

        /* Preview Area - High Contrast for Scanners */
        .preview-area {
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            background: #ffffff; border-radius: 16px; padding: 40px; border: 1px solid var(--border);
        }
        .qr-display {
            width: 300px; height: 300px; padding: 10px; border: 1px solid #eee;
            border-radius: 8px; display: flex; align-items: center; justify-content: center; margin-bottom: 24px;
        }
        .qr-display img { max-width: 100%; height: auto; image-rendering: crisp-edges; }
        
        .actions { display: flex; gap: 12px; opacity: 0; pointer-events: none; transition: 0.3s; }
        .actions.visible { opacity: 1; pointer-events: all; }
        .btn-secondary { background: white; border: 1px solid var(--border); padding: 10px 20px; border-radius: var(--radius); cursor: pointer; }

        @media (max-width: 768px) {
            .container { grid-template-columns: 1fr; }
            .preview-area { order: -1; padding: 20px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="controls">
            <div class="header-container">
                <img src="/favicon.png" alt="App Logo" class="header-logo">
                <h1>QR Studio</h1>
            </div>
            <p class="subtitle">Optimized for fast and reliable mobile scanning.</p>

            <div class="form-section">
                <div>
                    <label class="label">Destination URL / Data</label>
                    <input type="text" id="url" placeholder="https://example.com" value="https://example.com">
                </div>

                <div>
                    <label class="label">Logo Overlay (Optional)</label>
                    <div class="upload-container">
                        <input type="file" id="logoInput" accept="image/*">
                        <div id="placeholder">Click to upload logo</div>
                        <img src="" id="prev" style="max-width:50px; display:none; border-radius:4px;">
                    </div>
                </div>

                <div class="color-row">
                    <div class="color-control"><span>Color</span><input type="color" id="fg" value="#000000"></div>
                    <div class="color-control"><span>BG</span><input type="color" id="bg" value="#ffffff"></div>
                </div>

                <button class="btn-primary" onclick="generate()">Generate High-Def QR</button>
            </div>
        </div>

        <div class="preview-area">
            <div id="qrResult" style="display:none">
                <div class="qr-display"><img id="resImg"></div>
                <div class="actions" id="acts">
                    <button class="btn-secondary" onclick="download()">Download PNG</button>
                    <button class="btn-secondary" onclick="location.reload()">Reset</button>
                </div>
            </div>
            <div id="empty">📱 Instant Scan Preview</div>
        </div>
    </div>

    <script>
        let centerLogo = null;
        document.getElementById('logoInput').onchange = (e) => {
            if (!e.target.files[0]) return;
            const reader = new FileReader();
            reader.onload = (ev) => {
                centerLogo = ev.target.result;
                document.getElementById('prev').src = centerLogo;
                document.getElementById('prev').style.display = 'block';
                document.getElementById('placeholder').style.display = 'none';
            };
            reader.readAsDataURL(e.target.files[0]);
        };

        async function generate() {
            const val = document.getElementById('url').value.trim();
            if(!val) return alert("Please enter data");

            const btn = document.querySelector('.btn-primary');
            btn.innerText = "Optimizing...";
            btn.disabled = true;

            try {
                const res = await fetch('/generate', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        data: val,
                        fg: document.getElementById('fg').value,
                        bg: document.getElementById('bg').value,
                        logo: centerLogo
                    })
                });
                const data = await res.json();
                if(data.success) {
                    document.getElementById('resImg').src = data.image;
                    document.getElementById('qrResult').style.display = 'block';
                    document.getElementById('empty').style.display = 'none';
                    document.getElementById('acts').classList.add('visible');
                }
            } catch (err) {
                alert("Generation failed.");
            } finally {
                btn.innerText = "Generate High-Def QR";
                btn.disabled = false;
            }
        }

        function download() {
            const a = document.createElement('a');
            a.download = 'high_def_qr.png';
            a.href = document.getElementById('resImg').src;
            a.click();
        }
    </script>
</body>
</html>
"""

# ==========================================================
# BACKEND: HIGH-EFFICIENCY SCANNING LOGIC
# ==========================================================

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/favicon.png')
def serve_circular_favicon():
    try:
        img_path = os.path.join(os.getcwd(), 'qr_logo.png')
        if not os.path.exists(img_path): return "Logo missing", 404
        img = Image.open(img_path).convert("RGBA")
        size = min(img.size)
        img = ImageOps.fit(img, (size, size), centering=(0.5, 0.5))
        mask = Image.new('L', (size, size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, size, size), fill=255)
        output = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        output.paste(img, (0, 0), mask=mask)
        buf = io.BytesIO()
        output.save(buf, format='PNG')
        buf.seek(0)
        return send_file(buf, mimetype='image/png')
    except: return "Error", 500

@app.route('/generate', methods=['POST'])
def generate():
    try:
        req = request.json
        
        # 1. VERSION=NONE allows auto-scaling based on data length
        # 2. BOX_SIZE=20 ensures high resolution (approx 800x800px)
        # 3. BORDER=4 is the standard "Quiet Zone" required for scanners
        qr = qrcode.QRCode(
            version=None, 
            error_correction=qrcode.constants.ERROR_CORRECT_H, 
            box_size=20, 
            border=4
        )
        qr.add_data(req['data'])
        qr.make(fit=True)
        
        # Convert to RGB to ensure sharp contrast
        img = qr.make_image(fill_color=req.get('fg'), back_color=req.get('bg')).convert('RGB')

        if req.get('logo'):
            header, encoded = req['logo'].split(",", 1)
            logo_data = base64.b64decode(encoded)
            logo = Image.open(io.BytesIO(logo_data)).convert("RGBA")
            
            qr_w, qr_h = img.size
            # Keep logo to 18% of QR size to prevent breaking the scan
            l_size = int(qr_w * 0.18) 
            logo = logo.resize((l_size, l_size), Image.LANCZOS)
            
            # Badge with clear white margin to isolate logo from QR pixels
            b_size = l_size + int(l_size * 0.3)
            badge = Image.new('RGBA', (b_size, b_size), (255, 255, 255, 255))
            draw = ImageDraw.Draw(badge)
            draw.rounded_rectangle([(0,0),(b_size,b_size)], radius=int(b_size*0.2), fill='white')
            
            badge.paste(logo, ((b_size-l_size)//2, (b_size-l_size)//2), logo)
            img.paste(badge.convert("RGB"), ((qr_w-b_size)//2, (qr_h-b_size)//2))

        # Output high-quality PNG
        buf = io.BytesIO()
        img.save(buf, format='PNG', optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode()
        
        return jsonify({'success': True, 'image': f'data:image/png;base64,{b64}'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
