from flask import Flask, request, render_template, redirect, session
from datetime import datetime, timedelta, timezone
from collections import defaultdict
import random
import string

app = Flask(__name__)
app.secret_key = 'very_secret_key'

request_log = defaultdict(list)
CAPTCHA_THRESHOLD = 10  # Max requests per IP per minute
CAPTCHA_TIMEOUT = timedelta(minutes=5)

# Generate a random 6-character alphanumeric CAPTCHA string
def generate_captcha():
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(6))

@app.route('/', methods=['GET', 'POST'])
def index():
    ip = request.remote_addr
    now = datetime.now(timezone.utc)
    request_log[ip] = [t for t in request_log[ip] if now - t < timedelta(minutes=1)]
    request_log[ip].append(now)

    show_captcha = False
    error = None

    # Check if CAPTCHA is required
    if 'captcha_passed_at' not in session or (now - session['captcha_passed_at']) > CAPTCHA_TIMEOUT:
        if len(request_log[ip]) > CAPTCHA_THRESHOLD or session.get('captcha_required'):
            show_captcha = True
            session['captcha_required'] = True
            # Only generate a new CAPTCHA if not already stored
            if 'captcha_value' not in session:
                session['captcha_value'] = generate_captcha()

    # CAPTCHA form submission
    if request.method == 'POST':
        answer = request.form.get('captcha_input', '').strip()
        expected = session.get('captcha_value', '')
        if answer and str(answer).lower() == str(expected).lower():  # ✅ Fixed here
            session['captcha_required'] = False
            session['captcha_passed_at'] = datetime.now(timezone.utc)
            session.pop('captcha_value', None)
            return redirect('/')
        else:
            error = "Incorrect CAPTCHA answer."

    return render_template(
        'index.html',
        show_captcha=show_captcha,
        captcha_value=session.get('captcha_value'),
        error=error
    )

if __name__ == "__main__":
    app.run(port=5000, debug=True)  # <-- specify port 6000 explicitly
