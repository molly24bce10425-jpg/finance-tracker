from flask import Flask, request, jsonify
from flask_cors import CORS

from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)

import bcrypt
from datetime import datetime

app = Flask(__name__)

# =========================================
# CORS
# =========================================

CORS(app)

# =========================================
# JWT CONFIG
# =========================================

app.config["JWT_SECRET_KEY"] = "finance_secret_key"

jwt = JWTManager(app)

# =========================================
# TEMP DATABASE
# =========================================

users = []

transactions = []

# =========================================
# HOME ROUTE
# =========================================

@app.route("/")
def home():

    return jsonify({
        "message": "Finance Tracker Backend Running"
    })

# =========================================
# SIGNUP
# =========================================

@app.route("/signup", methods=["POST"])
def signup():

    data = request.json

    username = data.get("username")
    password = data.get("password")

    if not username or not password:

        return jsonify({
            "message": "Username and Password required"
        }), 400

    # CHECK IF USER EXISTS

    for user in users:

        if user["username"] == username:

            return jsonify({
                "message": "User already exists"
            }), 400

    # HASH PASSWORD

    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    users.append({
        "username": username,
        "password": hashed_password
    })

    return jsonify({
        "message": "Signup successful"
    })

# =========================================
# LOGIN
# =========================================

@app.route("/login", methods=["POST"])
def login():

    data = request.json

    username = data.get("username")
    password = data.get("password")

    if not username or not password:

        return jsonify({
            "message": "Username and Password required"
        }), 400

    for user in users:

        if user["username"] == username:

            if bcrypt.checkpw(
                password.encode("utf-8"),
                user["password"]
            ):

                token = create_access_token(
                    identity=username
                )

                return jsonify({
                    "token": token,
                    "message": "Login successful"
                })

    return jsonify({
        "message": "Invalid username or password"
    }), 401

# =========================================
# ADD TRANSACTION
# =========================================

@app.route("/add", methods=["POST"])
@jwt_required()
def add_transaction():

    current_user = get_jwt_identity()

    data = request.json

    amount = data.get("amount")
    category = data.get("category")
    transaction_type = data.get("type")

    if amount is None:

        return jsonify({
            "message": "Amount required"
        }), 400

    transaction = {

        "id": len(transactions) + 1,

        "username": current_user,

        "amount": amount,

        "category": category,

        "type": transaction_type,

        "date": datetime.now().strftime(
            "%d-%m-%Y %H:%M"
        )
    }

    transactions.append(transaction)

    return jsonify({
        "message": "Transaction added successfully"
    })

# =========================================
# GET TRANSACTIONS
# =========================================

@app.route("/transactions", methods=["GET"])
@jwt_required()
def get_transactions():

    current_user = get_jwt_identity()

    user_transactions = [

        t for t in transactions
        if t["username"] == current_user
    ]

    return jsonify(user_transactions)

# =========================================
# SUMMARY
# =========================================

@app.route("/summary", methods=["GET"])
@jwt_required()
def summary():

    current_user = get_jwt_identity()

    user_transactions = [

        t for t in transactions
        if t["username"] == current_user
    ]

    income = sum(

        t["amount"]

        for t in user_transactions

        if t["type"] == "income"
    )

    expense = sum(

        t["amount"]

        for t in user_transactions

        if t["type"] == "expense"
    )

    balance = income - expense

    return jsonify({

        "income": income,

        "expense": expense,

        "balance": balance
    })

# =========================================
# DELETE TRANSACTION
# =========================================

@app.route("/delete/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_transaction(id):

    global transactions

    current_user = get_jwt_identity()

    transactions = [

        t for t in transactions

        if not (
            t["id"] == id and
            t["username"] == current_user
        )
    ]

    return jsonify({
        "message": "Transaction deleted"
    })

# =========================================
# RUN SERVER
# =========================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )