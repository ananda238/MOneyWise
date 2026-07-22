 from flask import Flask, request, jsonify
import os
import mysql.connector

app = Flask(__name__)

# Konfigurasi Database MySQL (Railway / Local)
db_config = {
    "host": os.environ.get("MYSQLHOST", "gondola.proxy.rlwy.net"),
    "port": int(os.environ.get("MYSQLPORT", 44101)),
    "user": os.environ.get("MYSQLUSER", "root"),
    "password": os.environ.get("MYSQLPASSWORD", "PASSWORD_ANDA"),
    "database": os.environ.get("MYSQLDATABASE", "moneywise_db")
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

# Root route untuk cek status API
@app.route('/', methods=['GET'])
def home():
    return jsonify({"status": "success", "message": "API MoneyWise is running!"}), 200

# 1. Endpoint Register
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    
    if not name or not email or not password:
        return jsonify({"status": "error", "message": "Semua field harus diisi"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "message": "Registrasi berhasil"}), 201
    except mysql.connector.Error as err:
        return jsonify({"status": "error", "message": str(err)}), 500

# 2. Endpoint Login
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            return jsonify({"status": "success", "message": "Login berhasil", "data": user}), 200
        else:
            return jsonify({"status": "error", "message": "Email atau password salah"}), 401
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# 3. Endpoint Get Transaksi (Menampilkan semua transaksi)
@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.id, t.user_id, u.name as user_name, t.type, t.amount, t.date, t.note 
            FROM transactions t 
            LEFT JOIN users u ON t.user_id = u.id
            ORDER BY t.date DESC
        """)
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "data": data}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# 4. Endpoint Tambah Transaksi
@app.route('/api/transactions', methods=['POST'])
def add_transaction():
    data = request.json
    user_id = data.get('user_id')
    trans_type = data.get('type') # 'income' atau 'expense'
    amount = data.get('amount')
    note = data.get('note')
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO transactions (user_id, type, amount, note) VALUES (%s, %s, %s, %s)",
            (user_id, trans_type, amount, note)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "message": "Transaksi berhasil ditambahkan"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# 5. Endpoint Hapus Transaksi
@app.route('/api/transactions/<int:id>', methods=['DELETE'])
def delete_transaction(id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM transactions WHERE id = %s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "message": "Transaksi berhasil dihapus"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
