from flask import Flask, jsonify
import sqlite3
import os

def get_db_connection():
    db_path = os.path.join(os.path.dirname(__file__), 'carsweb.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    # === JURUS SAKTI: BUAT TABEL OTOMATIS JIKA KOSONG ===
    conn.execute('''
        CREATE TABLE IF NOT EXISTS cars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT NOT NULL,
            model TEXT NOT NULL,
            year TEXT NOT NULL
        )
    ''')
    
    # Masukkan 1 data pancingan jika tabelnya kosong melompong
    cek_data = conn.execute('SELECT COUNT(*) FROM cars').fetchone()[0]
    if cek_data == 0:
        conn.execute("INSERT INTO cars (brand, model, year) VALUES ('Honda', 'Civic', '2024')")
        conn.commit()
    # ====================================================
    
    return conn

from peewee import *
from flask_restful import Resource, Api, reqparse 

app = Flask(__name__)
api = Api(app)

db = SqliteDatabase('carsweb.db')

class BaseModel(Model):
    class Meta:
        database = db

class TBCarsWeb(BaseModel):
    carname = TextField()
    carbrand = TextField() 
    carmodel = TextField()
    carprice = TextField()

def create_tables():
    with db:
        db.create_tables([TBCarsWeb])

@app.route('/')
def masukkeindeks():
    return "Server Ready"

@app.route('/read')
def readdata():
    rows = TBCarsWeb.select()    
    datas=[]

    for row in rows:
        datas.append({
            'id':row.id,
            'carname':row.carname,
            'carbrand':row.carbrand,
            'carmodel':row.carmodel,
            'carprice':row.carprice
        })
    return jsonify(datas)

class CAR(Resource):
    def get(self):
        rows = TBCarsWeb.select()    
        datas=[]

        for row in rows:
            datas.append({
            'id':row.id,
            'carname':row.carname,
            'carbrand':row.carbrand,
            'carmodel':row.carmodel,
            'carprice':row.carprice
        })
        return jsonify(datas)

    def post(self):
        parserData = reqparse.RequestParser()
        parserData.add_argument('carname')
        parserData.add_argument('carbrand')
        parserData.add_argument('carmodel')
        parserData.add_argument('carprice')

        parserAmbilData = parserData.parse_args()

        fName = parserAmbilData.get('carname')
        fBrand = parserAmbilData.get('carbrand')
        fModel = parserAmbilData.get('carmodel')
        fPrice = parserAmbilData.get('carprice')

        car_simpan = TBCarsWeb.create(
            carname = fName,
            carbrand = fBrand, 
            carmodel = fModel,
            carprice = fPrice
            )

        rows = TBCarsWeb.select()    
        datas=[]
        for row in rows:
            datas.append({
                'id':row.id,
                'carname':row.carname,
                'carbrand':row.carbrand,
                'carmodel':row.carmodel,
                'carprice':row.carprice
            })
        return jsonify(datas)

    def delete(self):
        parserData = reqparse.RequestParser()
        parserData.add_argument('carname')

        parserAmbilData = parserData.parse_args()

        fName = parserAmbilData.get('carname') 

        car_delete = TBCarsWeb.delete().where(TBCarsWeb.carname==fName)
        car_delete.execute()

        rows = TBCarsWeb.select()    
        datas=[]
        for row in rows:
            datas.append({
                'id':row.id,
                'carname':row.carname,
                'carbrand':row.carbrand,
                'carmodel':row.carmodel,
                'carprice':row.carprice
            })
        return jsonify(datas)

api.add_resource(CAR, '/cars/', endpoint="cars/")

from flask import jsonify, request
# Pastikan sudah ada import jsonify di bagian atas file kamu

# ==========================================
# FUNGSI SEARCH (WEB SERVICE / API)
# ==========================================
@app.route('/api/search', methods=['GET'])
def search_api():
    # Menangkap parameter pencarian dari URL
    query = request.args.get('keyword', '')
    
    conn = get_db_connection()
    cars = conn.execute(
        'SELECT * FROM cars WHERE brand LIKE ? OR model LIKE ?', 
        (f'%{query}%', f'%{query}%')
    ).fetchall()
    conn.close()
    
    # Mengubah format data tabel menjadi JSON (Dictionary)
    hasil = [dict(car) for car in cars]
    return jsonify(hasil)

# ==========================================
# FUNGSI UPDATE (WEB SERVICE / API)
# ==========================================
@app.route('/api/update/<int:id>', methods=['PUT', 'POST'])
def update_api(id):
    # Menangkap data JSON yang dikirimkan (misal lewat Postman)
    data = request.json or request.form
    brand = data.get('brand')
    model = data.get('model')
    year = data.get('year')

    conn = get_db_connection()
    conn.execute(
        'UPDATE cars SET brand = ?, model = ?, year = ? WHERE id = ?',
        (brand, model, year, id)
    )
    conn.commit()
    conn.close()
    
    # Mengembalikan respon status dalam format JSON
    return jsonify({
        "status": "sukses",
        "pesan": f"Data mobil ID {id} berhasil diperbarui"
    })

if __name__ == '__main__':
    create_tables()
    app.run(
        host = '0.0.0.0',
        debug = 'True',
        port=5012
        )
    
    