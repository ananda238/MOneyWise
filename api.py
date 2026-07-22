import os
from flask import Flask, jsonify
import mysql.connector

app = Flask(__name__)

db_config = {
    "host": os.environ.get("MYSQLHOST", "gondola.proxy.rlwy.net"),
    "port": int(os.environ.get("MYSQLPORT", 44101)),
    "user": os.environ.get("MYSQLUSER", "root"),
    "password": os.environ.get("MYSQLPASSWORD", "PASSWORD_RAILWAY_ANDA"),
    "database": os.environ.get("MYSQLDATABASE", "moneywise_db")
}

@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.id, u.name, t.type, t.amount, t.date, t.note 
            FROM transactions t 
            JOIN users u ON t.user_id = u.id
        """)
        transactions = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "data": transactions}), 200
    except mysql.connector.Error as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
