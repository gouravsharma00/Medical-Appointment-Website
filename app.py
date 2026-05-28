from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import random
import sqlite3
import razorpay
import os
import cloudinary
import cloudinary.uploader
from werkzeug.security import generate_password_hash, check_password_hash
import smtplib
from email.mime.text import MIMEText
from flask_wtf.csrf import CSRFProtect
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer

app = Flask(__name__)
app.secret_key = 'secret_key_123'
csrf = CSRFProtect(app)

# --- CLOUDINARY CONFIG (PASTE YOUR KEYS HERE) ---
cloudinary.config( 
  cloud_name = "dn9rsx8i8", 
  api_key = "436694212249727", 
  api_secret = "A-L9fEcNSEkOXLFbX4gcbxFd6uo" 
)

# --- RAZORPAY CONFIGURATION ---
RAZORPAY_KEY_ID = 'rzp_test_PLACEHOLDER' # Replace with your actual Key ID
RAZORPAY_KEY_SECRET = 'PLACEHOLDER_SECRET' # Replace with your actual Key Secret
razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

# --- FLASK-MAIL CONFIGURATION ---
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', "prabhudayal0177@gmail.com")
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', "hoqs ebdx fgct fken")
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True

mail = Mail(app)
s = URLSafeTimedSerializer(app.secret_key)

# --- EMAIL CONFIGURATION ---
SENDER_EMAIL = os.environ.get('MAIL_USERNAME', "prabhudayal0177@gmail.com")
SENDER_PASSWORD = os.environ.get('MAIL_PASSWORD', "hoqs ebdx fgct fken")
ADMIN_EMAIL = "prabhudayal0177@gmail.com"

def send_email(to_address, subject, body):
    try:
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = SENDER_EMAIL
        msg['To'] = to_address

        # Connect to Gmail's SSL port 465
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp_server:
            smtp_server.login(SENDER_EMAIL, SENDER_PASSWORD)
            smtp_server.sendmail(SENDER_EMAIL, to_address, msg.as_string())
    except Exception as e:
        print(f"Error sending email: {e}")

def generate_otp():
    return str(random.randint(100000, 999999))

# --- DATABASE CONNECTION ---
def get_db_connection():
    conn = sqlite3.connect('hospital.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # 1. User Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'Patient'
        )
    ''')
    
    # 2. Appointments Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            treatment TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            mode TEXT NOT NULL,
            payment_status TEXT,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # 3. Messages Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            message TEXT
        )
    ''')

    # 5. Public Videos Table (YouTube Style)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS public_videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uploader_name TEXT,
            title TEXT,
            video_url TEXT NOT NULL,
            views INTEGER DEFAULT 0,
            upload_date TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 6. Services Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            image_url TEXT
        )
    ''')

    # 7. Patient Records Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patient_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            file_name TEXT,
            file_url TEXT,
            uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Migration: Add address fields to users
    try:
        cursor.execute('ALTER TABLE users ADD COLUMN address TEXT')
        cursor.execute('ALTER TABLE users ADD COLUMN city TEXT')
        cursor.execute('ALTER TABLE users ADD COLUMN state TEXT')
        cursor.execute('ALTER TABLE users ADD COLUMN phone TEXT')
    except:
        pass

    # Migration: Add strict booking fields to appointments
    try:
        cursor.execute('ALTER TABLE appointments ADD COLUMN name TEXT')
        cursor.execute('ALTER TABLE appointments ADD COLUMN age INTEGER')
        cursor.execute('ALTER TABLE appointments ADD COLUMN phone TEXT')
        cursor.execute('ALTER TABLE appointments ADD COLUMN reason TEXT')
    except:
        pass

    # Migration: Add Premium features
    try:
        cursor.execute('ALTER TABLE public_videos ADD COLUMN is_premium INTEGER DEFAULT 0')
        # Demo: Make every 3rd video premium for testing
        cursor.execute('UPDATE public_videos SET is_premium = 1 WHERE id % 3 = 0')
    except:
        pass

    try:
        cursor.execute('ALTER TABLE users ADD COLUMN is_subscriber INTEGER DEFAULT 0')
    except:
        pass

    # Migration: Add age and gender to users for manual registration
    try:
        cursor.execute('ALTER TABLE users ADD COLUMN age INTEGER')
        cursor.execute('ALTER TABLE users ADD COLUMN gender TEXT')
    except:
        pass

    # 8. Doctors Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT,
            experience INTEGER,
            photo_url TEXT,
            bio TEXT
        )
    ''')

    # Migration: Add status to doctors
    try:
        cursor.execute("ALTER TABLE doctors ADD COLUMN status TEXT DEFAULT 'Pending'")
    except:
        pass

    # Seed Services if empty
    cursor.execute('SELECT count(*) FROM services')
    if cursor.fetchone()[0] == 0:
        diseases = [
            ("Cervical Spondylosis", "A degenerative condition affecting neck vertebrae causing pain and stiffness. We use Greeva Basti and cervical traction to restore flexibility.", "Hyper-realistic medical 3D render of the cervical spine (neck) showing vertebral disc degeneration, cross-section view, clean clinical white background, soft studio lighting, 8k resolution, anatomical accuracy."),
            ("Lumbar Spondylosis", "Age-related wear of spinal disks in the lower back leading to chronic pain. Treatments include Kati Basti and herbal steam therapy to alleviate pressure.", "Detailed anatomical illustration of the lower lumbar spine showing bone spurs and disc thinning, medical blue and white color palette, high definition, 8k, photorealistic style."),
            ("Osteoarthritis (Knee Pain)", "A joint disorder where protective cartilage wears down over time. We utilize Janu Basti and therapeutic ultrasound to improve joint mobility.", "Close-up medical visualization of a human knee joint showing worn cartilage and bone friction, educational cross-section, realistic textures, 8k, sharp focus, clinical aesthetic."),
            ("Frozen Shoulder", "Stiffness and pain in the shoulder joint that restricts range of motion. We use Nasyam and gentle mobilization techniques to unlock the shoulder capsule.", "Medical illustration of the human shoulder joint capsule showing inflammation and tightness (adhesive capsulitis), highlighted in soft red, translucent muscle layers, 8k, professional medical style."),
            ("Sciatica", "Pain radiating along the sciatic nerve from the lower back down the leg. Therapy includes deep tissue massage and Ayurvedic basti to relieve nerve compression.", "Full-body anatomical silhouette showing the sciatic nerve path glowing yellow from lower back down the leg, nervous system highlight, clean background, 8k, high-tech medical visualization."),
            ("Slip Disc (Herniated Disc)", "Occurs when the soft center of a spinal disc pushes through a crack in the casing. We focus on Meru Chikitsa and spinal decompression to reduce protrusion naturally.", "3D medical render of a herniated spinal disc compressing a spinal nerve root, macro view, detailed texture of the nucleus pulposus, clinical lighting, 8k, photorealistic."),
            ("Tennis Elbow", "Irritation of the tissue connecting the forearm muscle to the elbow. Treatment involves Agnikarma and myofascial release to heal the tendon.", "Anatomical illustration of the elbow joint highlighting the lateral epicondyle tendon with inflammation, muscular detail, white background, 8k, medical textbook style."),
            ("Plantar Fasciitis", "Inflammation of the tissue connecting the heel bone to the toes. We use Valuka Sweda and taping techniques to relieve heel pain effectively.", "Realistic medical illustration of the human foot anatomy showing the plantar fascia ligament, inflamed area highlighted, side profile view, 8k, clinical aesthetic."),
            ("Paralysis / Stroke Rehab", "Rehabilitation for loss of muscle function following a neurological injury. Our protocol integrates Pizhichil oil baths and neuromuscular re-education to restore function.", "Conceptual medical art representing stroke rehabilitation, showing a human brain with neural pathways reconnecting to limb muscles, blue glowing connections, 8k, futuristic medical style."),
            ("Migraine & Headaches", "Severe recurring headaches often accompanied by sensitivity to light. Therapies include Shirodhara and cranial massage to calm the nervous system.", "Artistic medical profile of a human head showing vascular dilation in the brain associated with migraine, soothing blue gradient background, 8k, detailed and clean."),
            ("Parkinson's Disease", "A progressive nervous system disorder affecting movement and causing tremors. We provide supportive care through Abhyanga and Rasayana therapy to manage symptoms.", "Microscopic medical visualization of neurons and dopamine neurotransmitters, synaptic gap, scientific accuracy, depth of field, 8k, high resolution."),
            ("Rheumatoid Arthritis", "An autoimmune disorder causing painful swelling and bone erosion in joints. Management includes Virechana and anti-inflammatory herbal packs to reduce flare-ups.", "Medical illustration of human hands showing joint inflammation and swelling, thermal imaging style overlay indicating heat/inflammation, 8k, realistic."),
            ("Psoriasis & Skin Issues", "Chronic autoimmune skin diseases that speed up the growth cycle of skin cells. Treatment focuses on Takradhara and blood purification therapies to soothe the skin.", "Close-up macro shot of skin texture showing a psoriasis plaque, split screen comparison with healthy skin, dermatological medical style, 8k, high detail."),
            ("Varicose Veins", "Enlarged, twisted veins appearing most commonly in the legs. We use Siravyadha and herbal applications to improve circulation and reduce visibility.", "Realistic medical illustration of human legs showing twisted varicose veins, anatomical view of the venous valves, clean background, 8k, educational."),
            ("Digestive Disorders (IBS)", "A disorder affecting the large intestine causing cramping and irregular bowel habits. We employ Panchakarma detox and dietary adjustments to restore gut health.", "3D medical render of the human digestive system focusing on the large intestine (colon), clean and modern medical style, soft lighting, 8k, anatomical accuracy."),
            ("Sports Injuries", "Injuries like sprains and strains occurring during physical activity. Our recovery plan includes Marmachikitsa and functional rehabilitation to ensure rapid healing.", "Dynamic medical illustration of a runner's leg muscles showing a muscle strain or ligament tear, 'x-ray' vision effect, high energy medical style, 8k, detailed.")
        ]
        cursor.executemany('INSERT INTO services (title, description, image_url) VALUES (?, ?, ?)', diseases)
        print(f"Seeded {len(diseases)} services.")

    conn.commit()
    conn.close()

# Run DB setup immediately
init_db()


# --- 1. MAIN PAGES ---

@app.route('/')
def home():
    conn = get_db_connection()
    # Show top 3 videos on home page
    try:
        videos = conn.execute('SELECT * FROM public_videos ORDER BY id DESC LIMIT 3').fetchall()
    except:
        videos = []
    
    # Fetch ALL services for the homepage
    services = conn.execute('SELECT * FROM services').fetchall()
    
    conn.close()
    return render_template('index.html', videos=videos, services=services)

@app.route('/doctors')
def doctors_page():
    conn = get_db_connection()
    doctors = conn.execute("SELECT * FROM doctors WHERE status = 'Approved'").fetchall()
    conn.close()
    return render_template('doctors.html', doctors=doctors)

@app.route('/about')
def about_page():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')
        
        # Send Email to Admin
        msg = Message(f"New Contact Inquiry from {name}",
                      sender=app.config['MAIL_USERNAME'],
                      recipients=[ADMIN_EMAIL])
        msg.body = f"Name: {name}\nEmail: {email}\n\nMessage:\n{message}"
        
        mail.send(msg)
        flash('Message sent successfully! We will contact you soon.', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html')

@app.route('/disease_detail/<disease_slug>')
def disease_detail(disease_slug):
    # Basic logic to prevent errors if disease detail is missing
    return render_template('disease_detail.html', disease={'name': disease_slug, 'short_desc': 'Details coming soon.', 'symptoms': [], 'treatment_desc': 'Contact us for more info.'})

@app.route('/submit_contact', methods=['POST'])
def submit_contact():
    name = request.form.get('name')
    phone = request.form.get('phone')
    message = request.form.get('message')
    
    conn = get_db_connection()
    conn.execute('INSERT INTO messages (name, phone, message) VALUES (?, ?, ?)', (name, phone, message))
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

@app.route('/add_doctor', methods=['GET', 'POST'])
def add_doctor():
    if request.method == 'POST':
        name = request.form.get('name')
        specialization = request.form.get('specialization')
        experience = request.form.get('experience')
        bio = request.form.get('bio')
        file = request.files.get('file')
        
        photo_url = ""
        if file:
            upload_result = cloudinary.uploader.upload(file)
            photo_url = upload_result['secure_url']
            
        conn = get_db_connection()
        conn.execute("INSERT INTO doctors (name, specialization, experience, photo_url, bio, status) VALUES (?, ?, ?, ?, ?, 'Pending')", (name, specialization, experience, photo_url, bio))
        conn.commit()
        conn.close()
        return redirect(url_for('doctors_page'))
    return render_template('add_doctor.html')


# --- NEW: SERVICES / TREATMENTS PAGE ---
@app.route('/treatments')
def treatments():
    conn = get_db_connection()
    services = conn.execute('SELECT * FROM services ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('services.html', services=services)

# --- NEW: DEDICATED AYURVEDA SECTION ---
@app.route('/ayurveda')
def ayurveda_page():
    conn = get_db_connection()
    # Filter specifically for the 5 Ayurvedic treatments
    titles = ['Panchakarma', 'Shirodhara', 'Nadi Pariksha', 'Abhyanga', 'Kati Vasti']
    placeholders = ','.join(['?'] * len(titles))
    query = f"SELECT * FROM services WHERE title IN ({placeholders})"
    services = conn.execute(query, titles).fetchall()
    conn.close()
    return render_template('ayurveda.html', services=services)

# --- 2. VIDEO GALLERY & UPLOAD ---

@app.route('/videos')
def video_gallery():
    conn = get_db_connection()
    videos = conn.execute('SELECT * FROM public_videos ORDER BY id DESC').fetchall()
    
    is_subscriber = False
    if 'user_id' in session:
        user = conn.execute('SELECT is_subscriber FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        if user and user['is_subscriber']:
            is_subscriber = True
            
    conn.close()
    return render_template('videos.html', videos=videos, is_subscriber=is_subscriber)

@app.route('/watch/<int:video_id>')
def watch_video(video_id):
    conn = get_db_connection()
    video = conn.execute('SELECT * FROM public_videos WHERE id = ?', (video_id,)).fetchone()
    
    if not video:
        conn.close()
        return redirect(url_for('video_gallery'))

    # Premium Check
    if video['is_premium']:
        if 'user_id' not in session:
            conn.close()
            flash("Please login to watch premium content.", "error")
            return redirect(url_for('login'))
        
        user = conn.execute('SELECT is_subscriber FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        if not user or not user['is_subscriber']:
            conn.close()
            flash("This is a Premium video. Please subscribe to watch.", "warning")
            return redirect(url_for('video_gallery'))

    # Increment Views
    conn.execute('UPDATE public_videos SET views = views + 1 WHERE id = ?', (video_id,))
    conn.commit()
    conn.close()
    
    if video:
        return render_template('watch.html', video=video)
    return redirect(url_for('video_gallery'))

@app.route('/subscribe')
def subscribe():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()

    # Create Razorpay Order (Amount in paise: 900 = ₹9)
    amount = 900 
    data = { "amount": amount, "currency": "INR", "receipt": f"order_rcptid_{session['user_id']}" }
    payment = razorpay_client.order.create(data=data)
    
    return render_template('subscribe.html', payment=payment, key_id=RAZORPAY_KEY_ID, user=user)

@app.route('/payment_success', methods=['POST'])
def payment_success():
    # Verify Signature
    params_dict = {
        'razorpay_order_id': request.form.get('razorpay_order_id'),
        'razorpay_payment_id': request.form.get('razorpay_payment_id'),
        'razorpay_signature': request.form.get('razorpay_signature')
    }
    
    try:
        razorpay_client.utility.verify_payment_signature(params_dict)
        conn = get_db_connection()
        conn.execute('UPDATE users SET is_subscriber = 1 WHERE id = ?', (session['user_id'],))
        conn.commit()
        conn.close()
        flash('Payment Successful! You are now a Premium Subscriber.', 'success')
    except razorpay.errors.SignatureVerificationError:
        flash('Payment Verification Failed!', 'error')
        
    return redirect(url_for('video_gallery'))

@app.route('/upload', methods=['GET', 'POST'])
def upload_page():
    if 'user' not in session: return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        file = request.files.get('file')
        
        if file:
            # Upload to Cloudinary
            upload_result = cloudinary.uploader.upload(file, resource_type="video")
            video_url = upload_result['secure_url']
            
            conn = get_db_connection()
            conn.execute('INSERT INTO public_videos (uploader_name, title, video_url) VALUES (?, ?, ?)',
                         (session['user'], title, video_url))
            conn.commit()
            conn.close()
            return redirect(url_for('video_gallery'))
            
    return render_template('upload.html')

# Add Delete Feature for Admins
@app.route('/delete_video/<int:video_id>')
def delete_video(video_id):
    if session.get('role') != 'Admin':
        return "Access Denied"
    
    conn = get_db_connection()
    conn.execute('DELETE FROM public_videos WHERE id = ?', (video_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('video_gallery'))


# --- 3. AUTHENTICATION (Login/Signup) ---

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Check if email exists first
        conn = get_db_connection()
        existing = conn.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        
        if existing:
            flash("Email already exists!", "error")
            return redirect(url_for('signup'))

        role = "Admin" if (name == "admin01" or email == "prabhudayal0177@gmail.com") else "Patient"
        hashed_password = generate_password_hash(password)
        otp = generate_otp()
        
        # Store in temporary session
        session['temp_user'] = {
            'name': name,
            'email': email,
            'password': hashed_password,
            'role': role,
            'otp': otp
        }
        
        send_email(email, "Verify Your Account", f"Your OTP for signup is: {otp}")
        return redirect(url_for('verify_signup'))
        
    return render_template('signup.html')

@app.route('/verify_signup', methods=['GET', 'POST'])
def verify_signup():
    if 'temp_user' not in session: return redirect(url_for('signup'))
    
    if request.method == 'POST':
        otp = request.form.get('otp')
        if otp == session['temp_user']['otp']:
            user_data = session['temp_user']
            conn = get_db_connection()
            conn.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)', 
                         (user_data['name'], user_data['email'], user_data['password'], user_data['role']))
            conn.commit()
            
            # Fetch the new user to get ID
            user = conn.execute('SELECT * FROM users WHERE email = ?', (user_data['email'],)).fetchone()
            conn.close()
            
            # Log them in
            session['user'] = user['name']
            session['role'] = user['role']
            session['user_id'] = user['id']
            session.pop('temp_user', None)
            
            flash('Account verified and created successfully!', 'success')
            if user['role'] == 'Admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid OTP. Please try again.', 'error')
            
    return render_template('verify_signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        
        # Check password (hashed or fallback plain text)
        valid_password = False
        if user:
            if check_password_hash(user['password'], password):
                valid_password = True
            elif user['password'] == password: # Fallback
                valid_password = True
        
        if valid_password:
            # Generate OTP for 2FA
            otp = generate_otp()
            session['temp_login'] = {
                'user_id': user['id'],
                'otp': otp
            }
            send_email(email, "Login Verification", f"Your Login OTP is: {otp}")
            return redirect(url_for('verify_login'))
            
        flash('Invalid login credentials', 'error')
            
    return render_template('login.html')

@app.route('/verify_login', methods=['GET', 'POST'])
def verify_login():
    if 'temp_login' not in session: return redirect(url_for('login'))
    
    if request.method == 'POST':
        otp = request.form.get('otp')
        if otp == session['temp_login']['otp']:
            user_id = session['temp_login']['user_id']
            
            conn = get_db_connection()
            user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
            conn.close()
            
            if user:
                session['user'] = user['name']
                # Force Admin role for specific email
                if user['email'] == 'prabhudayal0177@gmail.com':
                    session['role'] = 'Admin'
                else:
                    session['role'] = user['role']
                session['user_id'] = user['id']
                
                session.pop('temp_login', None)
                
                if session['role'] == 'Admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('dashboard'))
        else:
            flash('Invalid OTP', 'error')
            
    return render_template('verify_login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# --- FORGOT PASSWORD ---

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()

        if user:
            # Generate 4-digit OTP
            otp = str(random.randint(1000, 9999))
            session['reset_otp'] = otp
            session['reset_email'] = email
            
            # Print to terminal (Simulated Email)
            print(f"\n[MOCK EMAIL] Password Reset OTP for {email}: {otp}\n")
            
            flash('OTP sent to your email (Check Terminal).', 'info')
            return redirect(url_for('reset_password'))
        else:
            flash('Email not found.', 'error')
            return redirect(url_for('forgot_password'))
    return render_template('forgot_password.html')

@app.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    if 'reset_email' not in session:
        flash('Please initiate password reset first.', 'error')
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        otp = request.form.get('otp')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if otp != session.get('reset_otp'):
            flash('Invalid OTP. Please try again.', 'error')
            return redirect(url_for('reset_password'))
            
        if new_password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('reset_password'))
            
        hashed_password = generate_password_hash(new_password)
        conn = get_db_connection()
        conn.execute('UPDATE users SET password = ? WHERE email = ?', (hashed_password, session['reset_email']))
        conn.commit()
        conn.close()
        
        # Clear session
        session.pop('reset_otp', None)
        session.pop('reset_email', None)
        
        flash('Your password has been updated! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('reset_password.html')

# --- 4. BOOKING SYSTEM ---

@app.route('/book')
def book_page():
    # Pre-fill treatment from query parameter
    treatment = request.args.get('treatment', '')
    return render_template('booking.html', treatment=treatment)

@app.route('/send_sms_otp', methods=['POST'])
def send_sms_otp():
    data = request.get_json()
    phone = data.get('phone')
    
    if not phone or len(phone) < 10:
        return jsonify({'success': False, 'message': 'Invalid Phone Number'})
    
    otp = generate_otp()
    session['sms_otp'] = otp
    session['verifying_phone'] = phone
    session['sms_verified'] = False
    
    # Mock SMS - Print to Terminal
    print(f"\n[MOCK SMS] OTP for {phone}: {otp}\n")
    
    return jsonify({'success': True, 'message': 'OTP sent successfully!'})

@app.route('/verify_sms_otp', methods=['POST'])
def verify_sms_otp():
    data = request.get_json()
    user_otp = data.get('otp')
    
    if 'sms_otp' in session and session['sms_otp'] == user_otp:
        session['sms_verified'] = True
        return jsonify({'success': True, 'message': 'Phone Verified!'})
    
    return jsonify({'success': False, 'message': 'Invalid OTP'})

@app.route('/book_appointment', methods=['POST'])
def book_appointment():
    if 'user' not in session: return redirect(url_for('login'))
    
    # Server-Side Validation
    name = request.form.get('name')
    age = request.form.get('age')
    phone = request.form.get('phone')
    date = request.form.get('date')
    time = request.form.get('time')
    reason = request.form.get('reason')
    treatment = request.form.get('treatment')
    
    if not all([name, age, phone, date, time, reason]):
        flash('All fields are mandatory.', 'error')
        return redirect(url_for('book_page', treatment=treatment))
        
    if not session.get('sms_verified') or session.get('verifying_phone') != phone:
        flash('Mobile number verification failed or mismatched.', 'error')
        return redirect(url_for('book_page', treatment=treatment))

    conn = get_db_connection()
    conn.execute('''
        INSERT INTO appointments (user_id, treatment, name, age, phone, date, time, reason, mode, payment_status) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Clinic', 'Pay at Clinic')''',
        (session['user_id'], treatment, name, age, phone, date, time, reason)
    )
    conn.commit()
    conn.close()
    
    # Clear OTP session
    session.pop('sms_otp', None)
    session.pop('sms_verified', None)
    session.pop('verifying_phone', None)
    
    # Notify Admin
    subject = f"New Appointment: {name} ({treatment})"
    body = f"Patient: {name}\nAge: {age}\nPhone: {phone}\nReason: {reason}\nDate: {date} at {time}"
    send_email(ADMIN_EMAIL, subject, body)
    
    flash('Appointment booked successfully!', 'success')
    return redirect(url_for('dashboard'))

# --- 5. DASHBOARDS (Admin & Patient) ---

@app.route('/dashboard')
def dashboard():
    if 'user' not in session: return redirect(url_for('login'))
    
    # Redirect Admin to Admin Dashboard
    if session.get('role') == 'Admin':
        return redirect(url_for('admin_dashboard'))

    conn = get_db_connection()
    
    # Fetch Patient's specific data
    query = '''
        SELECT appointments.* 
        FROM appointments 
        WHERE appointments.user_id = ? 
        ORDER BY appointments.date DESC
    '''
    sessions = conn.execute(query, (session['user_id'],)).fetchall()
    
    # Get Patient's uploaded videos
    try:
        my_uploads = conn.execute('SELECT * FROM public_videos WHERE uploader_name = ? ORDER BY id DESC', (session['user'],)).fetchall()
    except:
        my_uploads = []

    # Fetch Patient Records
    records = conn.execute('SELECT * FROM patient_records WHERE user_id = ? ORDER BY id DESC', (session['user_id'],)).fetchall()
        
    conn.close()
    return render_template('dashboard.html', user=session['user'], sessions=sessions, my_uploads=my_uploads, records=records)

@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'Admin': return "Access Denied", 403
    conn = get_db_connection()
    
    # Get appointments with patient names
    appointments = conn.execute('''
        SELECT appointments.*, users.name as patient_name 
        FROM appointments 
        LEFT JOIN users ON appointments.user_id = users.id 
        ORDER BY date DESC
    ''').fetchall()
    
    # Fetch Statistics for Graphics
    total_patients = conn.execute("SELECT COUNT(*) FROM users WHERE role='Patient'").fetchone()[0]
    total_appointments = conn.execute("SELECT COUNT(*) FROM appointments").fetchone()[0]
    total_views = conn.execute("SELECT SUM(views) FROM public_videos").fetchone()[0] or 0
    
    # Data for Charts (Appointments by Status)
    status_counts = conn.execute("SELECT status, COUNT(*) FROM appointments GROUP BY status").fetchall()
    chart_data = {row['status']: row[1] for row in status_counts}

    messages = conn.execute('SELECT * FROM messages ORDER BY id DESC').fetchall()
    
    # Fetch Services for Management Section
    services = conn.execute('SELECT * FROM services ORDER BY id DESC').fetchall()
    
    conn.close()
    return render_template('admin_dashboard.html', appointments=appointments, messages=messages, stats={'patients': total_patients, 'appointments': total_appointments, 'views': total_views}, chart_data=chart_data, services=services)

@app.route('/admin/confirm/<int:id>')
def admin_confirm(id):
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    conn = get_db_connection()
    conn.execute('UPDATE appointments SET status = "Confirmed" WHERE id = ?', (id,))
    conn.commit()
    
    # 2. Notify Patient of Confirmation
    appt = conn.execute('SELECT * FROM appointments WHERE id = ?', (id,)).fetchone()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (appt['user_id'],)).fetchone()
    
    if user and user['email']:
        subject = f"Your appointment on {appt['date']} has been confirmed."
        body = f"Hello {user['name']},\n\nYour appointment for {appt['treatment']} has been confirmed.\n\nDate: {appt['date']}\nTime: {appt['time']}\nMode: {appt['mode']}\n\nPlease join on time."
        send_email(user['email'], subject, body)
        
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject/<int:id>')
def admin_reject(id):
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    conn = get_db_connection()
    conn.execute('UPDATE appointments SET status = "Rejected" WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/delete_appointment/<int:id>')
def delete_appointment(id):
    if 'user' not in session: return redirect(url_for('login'))
    conn = get_db_connection()
    conn.execute('DELETE FROM appointments WHERE id = ? AND user_id = ?', (id, session['user_id']))
    conn.commit()
    conn.close()
    flash('Appointment deleted successfully', 'info')
    return redirect(url_for('dashboard'))

# --- ADMIN SERVICE MANAGEMENT ---

@app.route('/admin/add_service', methods=['POST'])
def add_service():
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    
    title = request.form.get('title')
    description = request.form.get('description')
    file = request.files.get('file')
    
    image_url = ""
    if file:
        upload_result = cloudinary.uploader.upload(file)
        image_url = upload_result['secure_url']
        
    conn = get_db_connection()
    conn.execute('INSERT INTO services (title, description, image_url) VALUES (?, ?, ?)',
                 (title, description, image_url))
    conn.commit()
    conn.close()
    flash('Service added successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_service/<int:service_id>')
def delete_service(service_id):
    if session.get('role') != 'Admin': return "Access Denied"
    conn = get_db_connection()
    conn.execute('DELETE FROM services WHERE id = ?', (service_id,))
    conn.commit()
    conn.close()
    flash('Service deleted successfully', 'success')
    return redirect(url_for('admin_dashboard'))

# --- NEW: FULL SERVICE CMS ---

@app.route('/admin/services')
def admin_services():
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    conn = get_db_connection()
    services = conn.execute('SELECT * FROM services ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('admin_services.html', services=services)

@app.route('/admin/edit_service/<int:id>', methods=['GET', 'POST'])
def edit_service(id):
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    conn = get_db_connection()
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        file = request.files.get('file')
        
        # Scenario B: New photo uploaded
        if file and file.filename != '':
            upload_result = cloudinary.uploader.upload(file)
            image_url = upload_result['secure_url']
            conn.execute('UPDATE services SET title = ?, description = ?, image_url = ? WHERE id = ?',
                         (title, description, image_url, id))
        # Scenario A: Text only update
        else:
            conn.execute('UPDATE services SET title = ?, description = ? WHERE id = ?',
                         (title, description, id))
        
        conn.commit()
        conn.close()
        flash('Service updated successfully!', 'success')
        return redirect(url_for('admin_services'))
        
    service = conn.execute('SELECT * FROM services WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if not service: return redirect(url_for('admin_services'))
    return render_template('edit_service.html', service=service)

# --- ADMIN PATIENT DETAIL VIEW ---

@app.route('/admin/patient/<int:user_id>')
def admin_patient_detail(user_id):
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    
    conn = get_db_connection()
    
    # Fetch User Details
    patient = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    
    if not patient:
        conn.close()
        return "Patient not found", 404
        
    # Fetch Medical Records & History
    records = conn.execute('SELECT * FROM patient_records WHERE user_id = ? ORDER BY uploaded_at DESC', (user_id,)).fetchall()
    appointments = conn.execute('SELECT * FROM appointments WHERE user_id = ? ORDER BY date DESC', (user_id,)).fetchall()
    
    conn.close()
    return render_template('admin_patient_detail.html', patient=patient, records=records, appointments=appointments)

# --- ADMIN PATIENT MASTER LIST ---

@app.route('/admin/patients')
def admin_patients_list():
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    
    conn = get_db_connection()
    patients = conn.execute("SELECT * FROM users WHERE role='Patient' ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('admin_patients.html', patients=patients)

@app.route('/admin/add_patient', methods=['GET', 'POST'])
def admin_add_patient():
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        age = request.form.get('age')
        gender = request.form.get('gender')
        
        conn = get_db_connection()
        
        # Check if email exists
        existing = conn.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone()
        if existing:
            conn.close()
            flash('Email already registered!', 'error')
            return redirect(url_for('admin_add_patient'))
            
        # Create Patient with default password '123456'
        hashed_password = generate_password_hash('123456')
        try:
            conn.execute('INSERT INTO users (name, email, password, role, phone, age, gender) VALUES (?, ?, ?, ?, ?, ?, ?)',
                         (name, email, hashed_password, 'Patient', phone, age, gender))
            conn.commit()
            flash('Patient registered successfully! Default password is "123456".', 'success')
            conn.close()
            return redirect(url_for('admin_patients_list'))
        except Exception as e:
            conn.close()
            flash(f'Error: {e}', 'error')
            return redirect(url_for('admin_add_patient'))
            
    return render_template('admin_add_patient.html')

# --- ADMIN DOCTOR REQUESTS ---

@app.route('/admin/doctors')
def admin_doctors():
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    
    conn = get_db_connection()
    pending_doctors = conn.execute("SELECT * FROM doctors WHERE status = 'Pending' ORDER BY id DESC").fetchall()
    active_doctors = conn.execute("SELECT * FROM doctors WHERE status = 'Approved' ORDER BY id DESC").fetchall()
    conn.close()
    
    return render_template('admin_doctors.html', pending_doctors=pending_doctors, active_doctors=active_doctors)

@app.route('/admin/approve_doctor/<int:id>')
def approve_doctor(id):
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    
    conn = get_db_connection()
    conn.execute("UPDATE doctors SET status = 'Approved' WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Doctor approved successfully!', 'success')
    return redirect(url_for('admin_doctors'))

@app.route('/admin/reject_doctor/<int:id>')
def reject_doctor(id):
    if session.get('role') != 'Admin': return redirect(url_for('home'))
    
    conn = get_db_connection()
    # We delete the request if rejected/removed
    conn.execute("DELETE FROM doctors WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Doctor removed/rejected successfully.', 'info')
    return redirect(url_for('admin_doctors'))

# --- PATIENT RECORDS ---

@app.route('/upload_record', methods=['POST'])
def upload_record():
    if 'user' not in session: return redirect(url_for('login'))
    
    file = request.files.get('file')
    file_name = request.form.get('file_name')
    
    if file and file_name:
        upload_result = cloudinary.uploader.upload(file, resource_type="auto")
        file_url = upload_result['secure_url']
        
        conn = get_db_connection()
        conn.execute('INSERT INTO patient_records (user_id, file_name, file_url) VALUES (?, ?, ?)',
                     (session['user_id'], file_name, file_url))
        conn.commit()
        conn.close()
        flash('Medical record uploaded successfully!', 'success')
        
    return redirect(url_for('dashboard'))

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        city = request.form.get('city')
        state = request.form.get('state')
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        # Verify Current Password (Required for security)
        user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        
        if not user or not check_password_hash(user['password'], current_password):
            flash('Incorrect current password. Changes not saved.', 'error')
        elif new_password and new_password != confirm_password:
            flash('New passwords do not match.', 'error')
        else:
            try:
                # Update Name and Email
                conn.execute('UPDATE users SET name = ?, email = ?, phone = ?, address = ?, city = ?, state = ? WHERE id = ?', 
                             (name, email, phone, address, city, state, session['user_id']))
                session['user'] = name # Update session name
                
                # Update Password if provided
                if new_password:
                    hashed_new_password = generate_password_hash(new_password)
                    conn.execute('UPDATE users SET password = ? WHERE id = ?', (hashed_new_password, session['user_id']))
                    flash('Password updated successfully!', 'success')
                else:
                    flash('Profile updated successfully!', 'success')
                
                conn.commit()
            except sqlite3.IntegrityError:
                flash('Email already in use by another account.', 'error')
                
    # Fetch latest data to display in form
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()
    
    return render_template('settings.html', user=user)

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=True)