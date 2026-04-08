from flask import Flask, request, jsonify
from database import db
from models import User

app = Flask(__name__)

# 🔹 Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///skillswap.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# 🔹 Home Route
@app.route('/')
def home():
    return "Skill Swap Backend is running"


# 🔹 Signup API
@app.route('/signup', methods=['POST'])
def signup():
    data = request.json

    try:
        # Check if user already exists
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user:
            return jsonify({"message": "User already exists"}), 400

        user = User(
            name=data['name'],
            email=data['email'],
            skill=data['skill'],
            password=data['password']
        )

        db.session.add(user)
        db.session.commit()

        return jsonify({"message": "User registered successfully"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# 🔹 Login API (NEW ADDED)
@app.route('/login', methods=['POST'])
def login():
    data = request.json

    try:
        user = User.query.filter_by(
            email=data['email'],
            password=data['password']
        ).first()

        if user:
            return jsonify({
                "message": "Login successful",
                "user": {
                    "id": user.id,
                    "name": user.name,
                    "email": user.email,
                    "skill": user.skill
                }
            })
        else:
            return jsonify({"message": "Invalid email or password"}), 401

    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/add-skill', methods=['POST'])
def add_skill():
    data = request.json

    try:
        user = User.query.filter_by(email=data['email']).first()

        if not user:
            return jsonify({"message": "User not found"}), 404

        user.skill = data['skill']
        db.session.commit()

        return jsonify({"message": "Skill updated successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/search-skill', methods=['GET'])
def search_skill():
    skill = request.args.get('skill')

    users = User.query.filter(User.skill.ilike(f"%{skill}%")).all()

    result = []
    for user in users:
        result.append({
            "name": user.name,
            "email": user.email,
            "skill": user.skill
        })

    return jsonify(result)


# 🔹 Get Users API
@app.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()

    result = []
    for user in users:
        result.append({
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "skill": user.skill
        })

    return jsonify(result)


# 🔹 Run Server
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)