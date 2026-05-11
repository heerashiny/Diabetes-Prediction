from flask import Flask, render_template, request ,redirect, session,url_for, flash
import pandas as pd
from sklearn.linear_model import LogisticRegression
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from flask import send_file
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2
from tensorflow.keras.preprocessing import image
from tensorflow.keras.models import load_model
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input, decode_predictions
import numpy as np
from PIL import Image
try:
    model_cnn = load_model("model/food_model.h5")
    print("✅ Model loaded successfully")
   
# Pretrained model (backup)
    base_model = MobileNetV2(weights='imagenet')
except Exception as e:
    print(f"❌ Model loading failed: {e}")
    print("🔄 Retraining model...")
    # Import training code here and retrain
    from train_model import *
    model_cnn = model
    print("✅ Model retrained and ready")
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "fallback_key")
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ✅ ADD THIS
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)



import sqlite3

import sqlite3

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            age INTEGER,
            height REAL,
            weight REAL,
            gender TEXT,
            pregnant TEXT,
            profile_pic TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

def predict_food(img_path):
    try:
        img = image.load_img(img_path, target_size=(224,224))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0) / 255.0

        # 🔹 Step 1: Custom model
        prediction = model_cnn.predict(img_array, verbose=0)
        classes = ['apple','banana','burger','pizza']

        confidence = float(np.max(prediction))
        predicted_class = classes[np.argmax(prediction)]

        # ✅ If confident → use your model
        if confidence > 0.7:
            return predicted_class, confidence

        # 🔹 Step 2: Pretrained fallback
        img_pre = preprocess_input(img_array * 255)
        preds = base_model.predict(img_pre)
        decoded = decode_predictions(preds, top=1)[0][0]

        label = decoded[1]
        confidence = float(decoded[2])

        # 🔁 Mapping pretrained → your system
        if "banana" in label:
            return "banana", confidence
        elif "apple" in label:
            return "apple", confidence
        elif "pizza" in label:
            return "pizza", confidence
        elif "burger" in label:
            return "burger", confidence
        elif "nut" in label or "cashew" in label:
            return "cashews", confidence
        else:
            return label, confidence

    except Exception as e:
        print(f"Prediction error: {e}")
        return None, 0

# IMAGE DICTIONARY
food_images = {

    # Fruits
    "Apple": "images/apple.jpg",
    "Coconut": "images/coconut.jpg",
    "Blueberries": "images/blueberries.jpg",
    "Cherries": "images/cherries.jpg",
    "Avocado": "images/avocado.jpg",
    "Strawberry": "images/strawberry.jpg",

    # Vegetables
    "Spinach": "images/spinach.jpg",
    "Broccoli": "images/broccoli.jpg",
    "Carrot": "images/carrot.jpg",
    "Brinjal": "images/brinjal.jpg",
    "Bitter Gourd": "images/bittergourd.jpg",
    "Cabbage": "images/cabbage.jpg",
    "Onion": "images/onion.jpg",

    # Meat / Protein
    "Turkey": "images/turkey.jpg",
    "Salmon Fish": "images/salmon.jpg",
    "Tuna Fish": "images/tuna.jpg",
    "Lean Beef": "images/beef.jpg",
    "Pork": "images/pork.jpg",
    "Egg": "images/egg.jpg",

    # Dairy
    "Cheese": "images/cheese.jpg",
    "Yogurt": "images/yogurt.jpg",
    "Ghee": "images/ghee.jpg",
    "Buttermilk": "images/buttermilk.jpg",

    # Sugary foods
    "White Sugar": "images/white.jpg",
    "Brown Sugar": "images/brown.jpg",
    "Candy": "images/candy.jpg",
    "Sweets": "images/sweet.jpg",
    "Jaggery": "images/jaggery.jpg",

    # Drinks
    "Soft Drinks": "images/sdrinks.jpg",
    "Packaged Fruit Juices": "images/fruitjuice.jpg",
    "Energy Drink": "images/edrink.jpg",
    "Alcohol": "images/alcohol.jpg",
    "Tea & Coffee": "images/teacoffee.jpg",

    # Fried foods
    "French Fries": "images/frenchfries.jpg",
    "Fried Chicken": "images/friedchicken.jpg",
    "Fried Snacks": "images/friedsnacks.jpg",
    "Fried Sea Food": "images/friedseafood.jpg",

    # Processed meat
    "Bacon": "images/bacon.jpg",

    # Exercise
    "Walking": "images/walking.jpg",
    "Cycling": "images/cycling.jpg",
    "Swimming": "images/swimming.jpg",
    "Dancing": "images/dancing.jpg",
    "Jogging": "images/jogging.jpg",
    "Body Weight": "images/bodyweight.jpg",
    "Band Workout": "images/bandworkout.jpg",
    "Dumbbell Training": "images/dumbbell.jpg",
    "Functional Strength Training": "images/functionalstrength.jpg",

    # Yoga
    "Surya Namaskar": "images/suryanamaskar.jpg",
    "Ardha Matsyendrasana": "images/ardhamatsyendrasana.jpg",
    "Setu Bandhasana": "images/setubandhasana.jpg",
    "Bhujangasana": "images/bhujangasana.jpg",
    "Pranayama": "images/pranayama.jpg",

    # Pregnancy
    "Regular Prenatal Check-Ups": "images/checkup.jpg",
    "Blood Sugar Monitoring": "images/bloodsugar.jpg",
    "Healthy Meal Planning": "images/healthymeal.jpg",
    "Safe Physical Activity": "images/safeactivity.jpg",

    # Additional Fruits
    "Guava": "images/guava.jpg",
    "Orange": "images/orange.jpg",
    "Pear": "images/pear.jpg",
    "Pomegranate": "images/pomegranate.jpg",

    # Vegetables (additional)
    "Beans": "images/beans.jpg",
    "Cauliflower": "images/cauliflower.jpg",
    "Bottle Gourd": "images/bottlegourd.jpg",
    "Ridge Gourd": "images/ridgegourd.jpg",

    # Nuts & Seeds
    "Almonds": "images/almonds.jpg",
    "Walnuts": "images/walnuts.jpg",
    "Peanuts": "images/peanuts.jpg",
    "Chia Seeds": "images/chiaseeds.jpg",
    "Flaxseeds": "images/flaxseeds.jpg",

    # Millets
    "Finger Millet": "images/fingermillet.jpg",
    "Pearl Millet": "images/pearlmillet.jpg",
    "Foxtail Millet": "images/foxtailmillet.jpg",
    "Kodo Millet": "images/kodomillet.jpg",
    "Little Millet": "images/littlemillet.jpg",

    # Grains
    "Whole Wheat": "images/wholewheat.jpg",
    "Oats": "images/oats.jpg",
    "Brown Rice": "images/brownrice.jpg",

    # Pulses
    "Moong Dal": "images/moongdal.jpg",
    "Toor Dal": "images/toordal.jpg",
    "Chickpeas": "images/chickpeas.jpg",

    # Protein foods
    "Paneer": "images/paneer.jpg",
    "Sprouts": "images/sprouts.jpg",
}

# Load dataset
data = pd.read_csv("diabetes.csv")

X = data.drop("Outcome", axis=1)
y = data["Outcome"]

model = LogisticRegression(max_iter=1000)
model.fit(X, y)


# REGISTER PAGE
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, password)
            )
            conn.commit()
            flash("Registration successful! Please login.")
            return redirect(url_for('login'))
        except:
            flash("Username or Email already exists!")

        conn.close()

    return render_template('register.html')

# LOGIN PAGE
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()

            cursor.execute("SELECT age FROM users WHERE id=?", (user[0],))
            profile = cursor.fetchone()

            conn.close()

            session['user_id'] = user[0]
            session['username'] = user[1]

            if profile[0] is None:
                return redirect(url_for('profile'))
            else:
                return redirect(url_for('home'))   # ✅ CHANGED HERE
        else:
            flash("Invalid credentials")

    return render_template('login.html')


# FORGET PAGE
@app.route('/forgot', methods=['GET', 'POST'])
def forgot():
    if request.method == 'POST':
        email = request.form['email']
        new_password = request.form['new_password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        # Check if email exists
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()

        if user:
            hashed_password = generate_password_hash(new_password)

            cursor.execute(
                "UPDATE users SET password = ? WHERE email = ?",
                (hashed_password, email)
            )
            conn.commit()
            conn.close()

            flash("Password updated successfully. Please login.")
            return redirect(url_for('login'))
        else:
            conn.close()
            flash("Email not found.")

    return render_template("forgot.html")

# HOME PAGE
@app.route('/home')
def home():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    return render_template("home.html")

# PREDICT
@app.route('/predict', methods=['POST'])
def predict():

    # 🔒 Check login first
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Check profile data in database
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT height,weight,age FROM users WHERE id=?", (session['user_id'],))
    profile = cursor.fetchone()

    conn.close()

    if profile[0] is None or profile[1] is None or profile[2] is None:
        return redirect(url_for('profile'))

    # Medical Inputs from form
    pregnancies = float(request.form['pregnancies'])
    glucose = float(request.form['glucose'])
    bloodpressure = float(request.form['bloodpressure'])
    skinthickness = float(request.form['skinthickness'])
    insulin = float(request.form['insulin'])
    dpf = float(request.form['dpf'])

    # Profile Data from database
    height = float(profile[0])
    weight = float(profile[1])
    age = float(profile[2])

    # Calculate BMI
    bmi = weight / ((height / 100) ** 2)

    # Model Input
    input_data = [[pregnancies, glucose, bloodpressure,
                   skinthickness, insulin, bmi, dpf, age]]

    prediction = model.predict(input_data)

    if prediction[0] == 1:
        result = "Diabetic"
        recommendation = "Please consult a doctor immediately."
        show_tips = True
    else:
        result = "Non-Diabetic"
        recommendation = "Maintain healthy lifestyle."
        show_tips = False

    session['result'] = result
    session['bmi'] = bmi

    return render_template(
        'result.html',
        result=result,
        recommendation=recommendation,
        bmi=round(bmi, 2),
        show_tips=show_tips
    )
    
# PROFILE PAGE
@app.route('/profile', methods=['GET','POST'])
def profile():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        height = request.form['height']
        weight = request.form['weight']
        age = request.form['age']
        gender = request.form['gender']
        pregnant = request.form.get('pregnant', 'No')

        from werkzeug.utils import secure_filename

        file = request.files.get('profile_pic')
        filename = None

        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute("""
        UPDATE users SET
        height=?,
        weight=?,
        age=?,
        gender=?,
        pregnant=?,
        profile_pic=COALESCE(?, profile_pic)
        WHERE id=?
        """,(height,weight,age,gender,pregnant,filename,session['user_id']))

        conn.commit()
        conn.close()

        # ✅ ADD THIS (CRITICAL FIX)
        session['gender'] = gender
        session['pregnant'] = pregnant

        return redirect(url_for('home'))

    return render_template("profile.html")

# RESULT
@app.route('/result')
def result_page():
    # 🔒 Safety check
    if 'result' not in session:
        return redirect(url_for('home'))

    result = session.get('result')
    bmi = round(session.get('bmi', 0), 2)

    if result == "Diabetic":
        recommendation = "Please consult a doctor immediately."
        show_tips = True
    else:
        recommendation = "Maintain healthy lifestyle."
        show_tips = False

    return render_template(
        "result.html",
        result=result,
        bmi=bmi,
        recommendation=recommendation,
        show_tips=show_tips
    )

# ACCOUNT PAGE
@app.route('/account')
def account():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT username, age, height, weight, profile_pic
    FROM users WHERE id=?
    """, (session['user_id'],))

    user = cursor.fetchone()

    conn.close()

    # ✅ Calculate BMI
    if user[2] and user[3]:
        height = float(user[2])
        weight = float(user[3])
        bmi = round(weight / ((height / 100) ** 2), 2)
    else:
        bmi = 0

    return render_template("account.html", user=user, bmi=bmi, image=user[4])


# TIPS PAGE
@app.route('/tips')
def tips():
    # ✅ ADD SAFETY CHECK HERE
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    gender = session.get('gender')
    pregnant = session.get('pregnant')
    bmi = float(session.get('bmi', 0))
    result = session.get('result')

    bmi_category = ""

    if bmi == 0:
        bmi_category = "Not Calculated"
    elif bmi < 18.5:
        bmi_category = "Underweight"
    elif bmi < 25:
        bmi_category = "Normal"
    elif bmi < 30:
        bmi_category = "Overweight"
    else:
        bmi_category = "Obese"

    return render_template(
        "tips.html",
        result=session.get("result"),
        bmi_category=bmi_category,
        gender=session.get("gender"),
        pregnant=session.get("pregnant")
    )

# LOGOUT PAGE
@app.route('/logout')
def logout():

    saved = session.get('saved_foods', [])

    session.clear()

    session['saved_foods'] = saved

    return redirect(url_for('login'))

# SAVE SELECTED FOODS
@app.route('/save_foods', methods=['POST'])
def save_foods():

    selected = request.form.getlist('selected_foods')
    page_items = request.form.getlist('all_page_foods')

    saved = session.get('saved_foods', [])

    # remove items from this page
    saved = [item for item in saved if item not in page_items]

    # add selected items
    saved.extend(selected)

    session['saved_foods'] = list(set(saved))

    return redirect(request.referrer)

@app.route('/saved')
def saved_page():

    saved_items = session.get('saved_foods', [])

    foods = []

    for food in saved_items:

        img = food_images.get(food.title(), "images/default.jpg")

        foods.append({
            "name": food.title(),
            "image": img
        })

    return render_template('saved.html', foods=foods)

# DOWNLOAD PDF
@app.route('/download_pdf')
def download_pdf():

    foods = session.get('saved_foods', [])

    file_path = "saved_foods.pdf"
    doc = SimpleDocTemplate(file_path)
    elements = []

    styles = getSampleStyleSheet()

    elements.append(Paragraph("Saved Food List", styles['Heading1']))
    elements.append(Spacer(1, 12))

    for food in foods:
        elements.append(Paragraph(food, styles['Normal']))
        elements.append(Spacer(1, 8))

    doc.build(elements)

    return send_file(file_path, as_attachment=True)

#SCAN
@app.route('/scan')
def scan_page():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    return render_template("scan.html")    

# COMPREHENSIVE NUTRITION DATABASE FOR ALL FOOD TYPES
food_nutrition = {
    # FRUITS
    'apple': {
        'category': 'Fruits',
        'calories': 52,
        'carbs': 14,
        'protein': 0.3,
        'gi': 'Low (38)',
        'action': 'Allow',
        'recommendation': 'Low GI fruit rich in fiber. Safe for diabetics. Eat 1-2 medium apples daily.'
    },
    'banana': {
        'category': 'Fruits',
        'calories': 89,
        'carbs': 23,
        'protein': 1.1,
        'gi': 'Medium (51)',
        'action': 'Limit',
        'recommendation': 'Moderate carbs with medium GI. Consume in moderation (1/2 banana) with protein.'
    },
    'orange': {
        'category': 'Fruits',
        'calories': 62,
        'carbs': 15,
        'protein': 1.2,
        'gi': 'Low (43)',
        'action': 'Allow',
        'recommendation': 'Excellent source of vitamin C. Low GI, high fiber. Safe for diabetics.'
    },
    'grapes': {
        'category': 'Fruits',
        'calories': 69,
        'carbs': 18,
        'protein': 0.7,
        'gi': 'Medium (59)',
        'action': 'Limit',
        'recommendation': 'Moderate GI. Limit to 10-15 grapes per serving. Good source of antioxidants.'
    },
    'strawberry': {
        'category': 'Fruits',
        'calories': 32,
        'carbs': 7.7,
        'protein': 0.7,
        'gi': 'Low (41)',
        'action': 'Allow',
        'recommendation': 'Very low carb fruit. High in fiber and antioxidants. Excellent for diabetics.'
    },

    # VEGETABLES
    'broccoli': {
        'category': 'Vegetables',
        'calories': 34,
        'carbs': 7,
        'protein': 2.8,
        'gi': 'Very Low (15)',
        'action': 'Allow',
        'recommendation': 'Non-starchy vegetable, very low GI. Excellent for blood sugar control.'
    },
    'spinach': {
        'category': 'Vegetables',
        'calories': 23,
        'carbs': 3.6,
        'protein': 2.9,
        'gi': 'Very Low (15)',
        'action': 'Allow',
        'recommendation': 'Leafy green, very low carb. Rich in magnesium which helps insulin sensitivity.'
    },
    'carrot': {
        'category': 'Vegetables',
        'calories': 41,
        'carbs': 10,
        'protein': 0.9,
        'gi': 'Low (39)',
        'action': 'Allow',
        'recommendation': 'Low GI vegetable. High in beta-carotene. Safe when cooked properly.'
    },
    'cucumber': {
        'category': 'Vegetables',
        'calories': 15,
        'carbs': 3.6,
        'protein': 0.7,
        'gi': 'Very Low (15)',
        'action': 'Allow',
        'recommendation': 'Very low carb vegetable. Hydrating and fiber-rich. Excellent choice.'
    },
    'salad': {
        'category': 'Vegetables',
        'calories': 20,
        'carbs': 4,
        'protein': 1,
        'gi': 'Very Low (15)',
        'action': 'Allow',
        'recommendation': 'Mixed greens, very low carb. Add lean protein and healthy fats for complete meal.'
    },

    # FAST FOOD & PROCESSED
    'burger': {
        'category': 'Fast Food - Processed',
        'calories': 295,
        'carbs': 24,
        'protein': 14,
        'gi': 'High (68)',
        'action': 'Avoid',
        'recommendation': 'High saturated fat, refined carbs, and calories. Increases insulin resistance. Choose grilled lean protein alternatives.'
    },
    'pizza': {
        'category': 'Italian - Processed',
        'calories': 266,
        'carbs': 33,
        'protein': 11,
        'gi': 'High (73)',
        'action': 'Avoid',
        'recommendation': 'High refined carbs, saturated fat, and sodium. Causes glucose spikes. Avoid or limit to special occasions with portion control.'
    },
    'french_fries': {
        'category': 'Fast Food - Fried',
        'calories': 365,
        'carbs': 41,
        'protein': 4.5,
        'gi': 'High (75)',
        'action': 'Avoid',
        'recommendation': 'High GI, processed carbs, trans fats. Major glucose spike risk. Avoid completely.'
    },
    'fried_chicken': {
        'category': 'Fast Food - Fried',
        'calories': 320,
        'carbs': 10,
        'protein': 25,
        'gi': 'Medium (54)',
        'action': 'Avoid',
        'recommendation': 'High saturated fat, processed. Choose baked/grilled chicken instead.'
    },

    # NUTS & SEEDS
    'almonds': {
        'category': 'Nuts',
        'calories': 579,
        'carbs': 22,
        'protein': 21,
        'gi': 'Low (25)',
        'action': 'Allow',
        'recommendation': 'Healthy fats, protein, low GI. Portion control (10-15 nuts). Helps stabilize blood sugar.'
    },
    'cashews': {
        'category': 'Nuts',
        'calories': 553,
        'carbs': 30,
        'protein': 18,
        'gi': 'Low (27)',
        'action': 'Limit',
        'recommendation': 'Higher carbs than other nuts. Limit to 10 nuts. Good source of healthy fats.'
    },
    'peanuts': {
        'category': 'Nuts',
        'calories': 567,
        'carbs': 16,
        'protein': 26,
        'gi': 'Low (14)',
        'action': 'Allow',
        'recommendation': 'High protein, low GI. Good for blood sugar control. Watch portions.'
    },
    'walnuts': {
        'category': 'Nuts',
        'calories': 654,
        'carbs': 14,
        'protein': 15,
        'gi': 'Low (15)',
        'action': 'Allow',
        'recommendation': 'Omega-3 rich nuts. Low carb, high healthy fats. Excellent for heart health.'
    },

    # DRINKS
    'coca_cola': {
        'category': 'Soft Drinks',
        'calories': 140,
        'carbs': 39,
        'protein': 0,
        'gi': 'High (63)',
        'action': 'Avoid',
        'recommendation': 'Pure sugar, zero nutrition. Causes immediate glucose spike. Avoid all sugary drinks.'
    },
    'orange_juice': {
        'category': 'Fruit Juices',
        'calories': 112,
        'carbs': 26,
        'protein': 1.7,
        'gi': 'High (66)',
        'action': 'Avoid',
        'recommendation': 'High GI, concentrated sugar. Whole fruit is better. Avoid fruit juices.'
    },
    'coffee': {
        'category': 'Beverages',
        'calories': 2,
        'carbs': 0,
        'protein': 0.3,
        'gi': 'Low (0)',
        'action': 'Allow',
        'recommendation': 'Low carb, may improve insulin sensitivity. Black coffee preferred. Limit added sugar.'
    },
    'green_tea': {
        'category': 'Beverages',
        'calories': 0,
        'carbs': 0,
        'protein': 0,
        'gi': 'Low (0)',
        'action': 'Allow',
        'recommendation': 'Zero calories, antioxidants. May help with blood sugar control.'
    },

    # DAIRY & PROTEIN
    'greek_yogurt': {
        'category': 'Dairy',
        'calories': 59,
        'carbs': 4,
        'protein': 10,
        'gi': 'Low (11)',
        'action': 'Allow',
        'recommendation': 'High protein, low carb. Probiotics may help gut health. Choose plain, unsweetened.'
    },
    'cheese': {
        'category': 'Dairy',
        'calories': 402,
        'carbs': 3.4,
        'protein': 25,
        'gi': 'Low (0)',
        'action': 'Limit',
        'recommendation': 'High fat, low carb. Limit portions. Choose full-fat varieties for better satiety.'
    },
    'chicken_breast': {
        'category': 'Protein',
        'calories': 165,
        'carbs': 0,
        'protein': 31,
        'gi': 'Low (0)',
        'action': 'Allow',
        'recommendation': 'Lean protein, zero carbs. Excellent for blood sugar control. Grill or bake.'
    },
    'salmon': {
        'category': 'Protein',
        'calories': 206,
        'carbs': 0,
        'protein': 22,
        'gi': 'Low (0)',
        'action': 'Allow',
        'recommendation': 'Omega-3 rich fish. Excellent protein source. Anti-inflammatory benefits.'
    },

    # SNACKS
    'potato_chips': {
        'category': 'Snacks - Processed',
        'calories': 536,
        'carbs': 53,
        'protein': 7,
        'gi': 'High (72)',
        'action': 'Avoid',
        'recommendation': 'High GI, processed carbs, unhealthy fats. Major blood sugar spike risk.'
    },
    'dark_chocolate': {
        'category': 'Snacks',
        'calories': 546,
        'carbs': 61,
        'protein': 4.9,
        'gi': 'Medium (49)',
        'action': 'Limit',
        'recommendation': 'Antioxidants may help insulin sensitivity. Choose 70%+ cocoa. Very small portions.'
    },
    'popcorn': {
        'category': 'Snacks',
        'calories': 387,
        'carbs': 78,
        'protein': 13,
        'gi': 'High (85)',
        'action': 'Limit',
        'recommendation': 'High GI when processed. Air-popped with minimal oil is better. Small portions.'
    }
}

@app.route('/scan_food', methods=['POST'])
def scan_food():
    try:
        # Check if user is logged in
        if 'user_id' not in session:
            return redirect(url_for('login'))
        
        # Validate file exists
        if 'food_image' not in request.files:
            flash('No image file provided', 'error')
            return redirect(url_for('scan_page'))
        
        file = request.files['food_image']
        
        # Validate file is selected
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(url_for('scan_page'))
        
        # Validate file type
        ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
        if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS):
            flash('Invalid file type. Please upload an image (PNG, JPG, JPEG, GIF, BMP)', 'error')
            return redirect(url_for('scan_page'))
        
        # Validate file size (max 5MB)
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > 5 * 1024 * 1024:
            flash('File size exceeds 5MB limit', 'error')
            return redirect(url_for('scan_page'))
        
        # Sanitize filename
        import hashlib
        timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
        file_hash = hashlib.md5(file.filename.encode()).hexdigest()[:8]
        safe_filename = f"scan_{timestamp}_{file_hash}.png"
        
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], safe_filename)
        file.save(filepath)
        
        # Predict food with confidence
        result, confidence = predict_food(filepath)
        
        if result is None:
            flash('Failed to process image. Please try another image.', 'error')
            return redirect(url_for('scan_page'))
        
        # Check confidence threshold (60%)
        CONFIDENCE_THRESHOLD = 0.60
        if confidence < CONFIDENCE_THRESHOLD:
            # Store image info in session for manual selection
            session['pending_image'] = safe_filename
            session['pending_food'] = result
            session['pending_confidence'] = f"{confidence*100:.1f}%"
            return redirect(url_for('select_food_type'))
        
        # Get nutrition data
        nutrition = food_nutrition.get(result.lower())
        
        if not nutrition:
            flash('Food not recognized. Please try another image.', 'error')
            return redirect(url_for('scan_page'))
        
        return render_template("scan_result.html", 
                               food_name=result.capitalize(),
                               category=nutrition.get('category', 'Unknown'),
                               calories=nutrition['calories'],
                               carbs=nutrition['carbs'],
                               protein=nutrition['protein'],
                               gi=nutrition.get('gi', 'N/A'),
                               action=nutrition['action'],
                               recommendation=nutrition['recommendation'],
                               image=safe_filename,
                               confidence=f"{confidence*100:.1f}%")
    
    except Exception as e:
        print(f"Scan food error: {e}")
        flash(f'An error occurred: {str(e)}', 'error')
        return redirect(url_for('scan_page'))

# MANUAL FOOD TYPE SELECTION WHEN MODEL CAN'T IDENTIFY
@app.route('/select_food_type', methods=['GET', 'POST'])
def select_food_type():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if 'pending_image' not in session:
        return redirect(url_for('scan_page'))
    
    if request.method == 'POST':
        selected_food = request.form.get('food_type')
        if selected_food and selected_food in food_nutrition:
            nutrition = food_nutrition[selected_food]
            return render_template("scan_result.html", 
                                   food_name=selected_food.replace('_', ' ').title(),
                                   category=nutrition.get('category', 'Unknown'),
                                   calories=nutrition['calories'],
                                   carbs=nutrition['carbs'],
                                   protein=nutrition['protein'],
                                   gi=nutrition.get('gi', 'N/A'),
                                   action=nutrition['action'],
                                   recommendation=nutrition['recommendation'],
                                   image=session['pending_image'],
                                   confidence="Manual Selection")
        
        flash('Please select a valid food type', 'error')
        return redirect(url_for('select_food_type'))
    
    # Group foods by category for the template
    food_categories = {}
    for food_key, data in food_nutrition.items():
        category = data['category']
        if category not in food_categories:
            food_categories[category] = []
        food_categories[category].append({
            'key': food_key,
            'name': food_key.replace('_', ' ').title()
        })
    
    return render_template("select_food.html", 
                          food_categories=food_categories,
                          image=session['pending_image'])

# RECOMMENDED 
@app.route('/recommended')
def recommended():
    
    saved_items = session.get('saved_foods', [])

    return render_template(
        'recommended.html',
        saved_items=saved_items
    )

# AVOID
@app.route('/avoid')
def avoid():
    
    saved_items = session.get('saved_foods', [])

    return render_template(
        'avoid.html',
        saved_items=saved_items
    )

# EXCERCISE
@app.route('/exercise')
def exercise():
    
    saved_items = session.get('saved_foods', [])

    return render_template(
        'exercise.html',
        saved_items=saved_items
    )

# PREGNANCY
@app.route('/pregnancy')
def pregnancy():

    saved_items = session.get('saved_foods', [])

    return render_template(
        'pregnancy.html',
        saved_items=saved_items
    )

#COCONUT
@app.route('/coconut')
def coconut():
    return render_template('coconut.html')

#APPLE
@app.route('/apple')
def apple():
    return render_template('apple.html')

#CHERRIES
@app.route('/cherries')
def cherries():
    return render_template('cherries.html')

#BLUEBERRIES
@app.route('/blueberries')
def blueberries():
    return render_template('blueberries.html')        

#AVOCADO
@app.route('/avocado')
def avocado():
    return render_template('avocado.html')

#STRAWBERRY
@app.route('/strawberry')
def strawberry():
    return render_template('strawberry.html')

#SPINACH
@app.route('/spinach')
def spinach():
    return render_template('spinach.html')

#BROCCOLI
@app.route('/broccoli')
def broccoli():
    return render_template('broccoli.html')

#CARROT
@app.route('/carrot')
def carrot():
    return render_template('carrot.html')

#BRINJAL
@app.route('/brinjal')
def brinjal():
    return render_template('brinjal.html')

#BITTER GOURD
@app.route('/bittergourd')
def bittergourd():
    return render_template('bittergourd.html')

#Cabbage
@app.route('/cabbage')
def cabbage():
    return render_template('cabbage.html')

#Onion
@app.route('/onion')
def onion():
    return render_template('onion.html')

#Turkey
@app.route('/turkey')
def turkey():
    return render_template('turkey.html')

#Salmon Fish
@app.route('/salmon')
def salmon():
    return render_template('salmon.html')

#Tuna Fish
@app.route('/tuna')
def tuna():
    return render_template('tuna.html')

#BEEF
@app.route('/beef')
def beef():
    return render_template('beef.html')

#PORK
@app.route('/pork')
def pork():
    return render_template('pork.html')

#EGG
@app.route('/egg')
def egg():
    return render_template('egg.html')

#CHEESE
@app.route('/cheese')
def cheese():
    return render_template('cheese.html')   

#YOGURT
@app.route('/yogurt')
def yogurt():
    return render_template('yogurt.html') 

#GHEE
@app.route('/ghee')
def ghee():
    return render_template('ghee.html') 

#BUTTERMILK
@app.route('/buttermilk')
def buttermilk():
    return render_template('buttermilk.html') 

#WHITE SUGAR
@app.route('/white')
def white():
    return render_template('white.html')    

#BROWN SUGAR
@app.route('/brown')
def brown():
    return render_template('brown.html')

#CANDY
@app.route('/candy')
def candy():
    return render_template('candy.html')

#SWEETS
@app.route('/sweet')
def sweet():
    return render_template('sweet.html')

#JAGGERY
@app.route('/jaggery')
def jaggery():
    return render_template('jaggery.html')

#SOFT DRINKS
@app.route('/sdrinks')
def sdrinks():
    return render_template('sdrinks.html')

#PACKAGED FRUIT JUICES
@app.route('/fruitjuice')
def fruitjuice():
    return render_template('fruitjuice.html')

#ENERGY DRINK
@app.route('/edrink')
def edrink():
    return render_template('edrink.html')

#Alcohol
@app.route('/alcohol')
def alcohol():
    return render_template('alcohol.html')

#Tea & Coffee
@app.route('/teacoffee')
def teacoffee():
    return render_template('teacoffee.html')

#French Fries
@app.route('/frenchfries')
def frenchfries():
    return render_template('frenchfries.html')

#Fried Chicken
@app.route('/friedchicken')
def friedchicken():
    return render_template('friedchicken.html')

#Fried Snacks
@app.route('/friedsnacks')
def friedsnacks():
    return render_template('friedsnacks.html')

#Fried Sea Food
@app.route('/friedseafood')
def friedseafood():
    return render_template('friedseafood.html')

#Bacon
@app.route('/bacon')
def bacon():
    return render_template('bacon.html')

#Guava
@app.route('/guava')
def guava():
    return render_template('guava.html')

#Orange
@app.route('/orange')
def orange():
    return render_template('orange.html')

#Pomegranate
@app.route('/pomegranate')
def pomegranate():
    return render_template('pomegranate.html')

#Pear
@app.route('/pear')
def pear():
    return render_template('pear.html')

#Beans
@app.route('/beans')
def beans():
    return render_template('beans.html')

#Cauliflower
@app.route('/cauliflower')
def cauliflower():
    return render_template('cauliflower.html')

#Bottle Gourd
@app.route('/bottlegourd')
def bottlegourd():
    return render_template('bottlegourd.html')

#Ridge Gourd
@app.route('/ridgegourd')
def ridgegourd():
    return render_template('ridgegourd.html')

#Almonds
@app.route('/almonds')
def almonds():
    return render_template('almonds.html')

#Walnuts
@app.route('/walnuts')  
def walnuts():
    return render_template('walnuts.html')

#Peanuts
@app.route('/peanuts')
def peanuts():
    return render_template('peanuts.html')

#Chia Seeds
@app.route('/chiaseeds')
def chiaseeds():
    return render_template('chiaseeds.html')

#Flax Seeds
@app.route('/flaxseeds')
def flaxseeds():
    return render_template('flaxseeds.html')

#Finger Millet
@app.route('/fingermillet')
def fingermillet():
    return render_template('fingermillet.html')

#Pearl Millet
@app.route('/pearlmillet')
def pearlmillet():
    return render_template('pearlmillet.html')

#Foxtail Millet
@app.route('/foxtailmillet')
def foxtailmillet():
    return render_template('foxtailmillet.html')

#Kodo Millet
@app.route('/kodomillet')
def kodomillet():
    return render_template('kodomillet.html')

#Little Millet
@app.route('/littlemillet')
def littlemillet():
    return render_template('littlemillet.html')

#Whole Wheat
@app.route('/wholewheat')
def wholewheat():
    return render_template('wholewheat.html')

#Oats
@app.route('/oats')
def oats():
    return render_template('oats.html')

#Brown Rice
@app.route('/brownrice')    
def brownrice():
    return render_template('brownrice.html')

#Moong Dal
@app.route('/moongdal')
def moongdal():
    return render_template('moongdal.html')

#Toor Dal
@app.route('/toordal')
def toordal():
    return render_template('toordal.html')

#Chickpeas
@app.route('/chickpeas')
def chickpeas():
    return render_template('chickpeas.html')

#Paneer
@app.route('/paneer')
def paneer():
    return render_template('paneer.html')

#Sprouts
@app.route('/sprouts')
def sprouts():
    return render_template('sprouts.html')

#Walking
@app.route('/walking')
def walking():
    return render_template('walking.html')

#Cycling
@app.route('/cycling')
def cycling():
    return render_template('cycling.html')

#Swimming
@app.route('/swimming')
def swimming():
    return render_template('swimming.html')

#Dancing
@app.route('/dancing')
def dancing():
    return render_template('dancing.html')

#Jogging
@app.route('/jogging')
def jogging():
    return render_template('jogging.html')

# Body Weight
@app.route('/bodyweight')
def bodyweight():
    return render_template('bodyweight.html')

#Band Workout
@app.route('/bandworkout')
def bandworkout():
    return render_template('bandworkout.html')

#Dumbbell Training
@app.route('/dumbbell')
def dumbbell():
    return render_template('dumbbell.html')

#Functional Strength Training
@app.route('/functionalstrength')
def functionalstrength():
    return render_template('functionalstrength.html')

#Suryanamaskar
@app.route('/suryanamaskar')
def suryanamaskar():
    return render_template('suryanamaskar.html')

#Ardha Matsyendrasana
@app.route('/ardhamatsyendrasana')
def ardhamatsyendrasana():
    return render_template('ardhamatsyendrasana.html')

#Setu Bandhasana
@app.route('/setubandhasana')
def setubandhasana():
    return render_template('setubandhasana.html')

#Bhujangasana
@app.route('/bhujangasana')
def bhujangasana():
    return render_template('bhujangasana.html')

#Pranayama
@app.route('/pranayama')
def pranayama():
    return render_template('pranayama.html')

#Regular Prenatal Check-ups
@app.route('/checkup')
def checkup():
    return render_template('checkup.html')

#Blood Sugar Monitoring
@app.route('/bloodsugar')   
def bloodsugar():
    return render_template('bloodsugar.html')

#Healthy Meal Planning
@app.route('/healthymeal')
def healthymeal():
    return render_template('healthymeal.html')

#Safe Physical Activity
@app.route('/safeactivity')
def safeactivity():
    return render_template('safeactivity.html')

#Medication / Insulin (If Needed)
@app.route('/medication')
def medication():
    return render_template('medication.html')

#Stress Management & Reset
@app.route('/stress')
def stress():
    return render_template('stress.html')

@app.route('/', methods=['GET'])
def index():
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(debug=True)