from flask import Flask, request, render_template, redirect, session
from datetime import datetime, timedelta, timezone
from collections import defaultdict
import random
import string

app = Flask(__name__)
app.secret_key = 'very_secret_key'

request_log = defaultdict(list)
CAPTCHA_THRESHOLD = 5  # Max requests per IP per minute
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

    # Initialize ip_captcha_required in the session if it's not set
    if 'ip_captcha_required' not in session:
        session['ip_captcha_required'] = {}

    # Check if the IP exceeded the CAPTCHA threshold or is already required to do CAPTCHA
    if len(request_log[ip]) > CAPTCHA_THRESHOLD or session['ip_captcha_required'].get(ip, False):
        show_captcha = True
        session['ip_captcha_required'][ip] = True  # Mark the IP as requiring CAPTCHA
        if 'captcha_value' not in session:
            session['captcha_value'] = generate_captcha()

    # CAPTCHA form submission
    if request.method == 'POST':
        answer = request.form.get('captcha_input', '').strip()
        expected = session.get('captcha_value', '')
        if answer and str(answer).lower() == str(expected).lower():
            # Correct CAPTCHA: reset the session to allow access and remove CAPTCHA requirement
            session['ip_captcha_required'][ip] = False
            session['captcha_passed_at'] = datetime.now(timezone.utc)
            session.pop('captcha_value', None)  # Clear the CAPTCHA value after correct answer
            # Reset request log count after successful CAPTCHA pass
            request_log[ip] = []  # Clear previous requests
            return redirect('/')  # Redirect to the home page after success
        else:
            error = "Incorrect CAPTCHA answer."

    return render_template(
        'index.html',
        show_captcha=show_captcha,
        captcha_value=session.get('captcha_value'),
        error=error
    )

if __name__ == '__main__':
    app.run(debug=True)
