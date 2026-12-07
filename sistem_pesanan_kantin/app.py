import os
import uuid
import json
import hmac
from datetime import date, datetime, timedelta
from decimal import Decimal

import mysql.connector
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session, url_for, jsonify
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'kantinku-local-dev-key-change-this')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
UPLOAD_DIR = os.path.join(app.static_folder, 'uploads')
IMAGE_INDEX = os.path.join(app.instance_path, 'menu_images.json')
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(app.instance_path, exist_ok=True)

def read_menu_images():
    try:
        with open(IMAGE_INDEX, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def attach_menu_image(item):
    if item:
        item['foto_url'] = read_menu_images().get(str(item.get('id_menu')), '')
    return item

def save_menu_image(upload, menu_id):
    if not upload or not upload.filename:
        return
    filename = secure_filename(upload.filename)
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError('Format foto harus PNG, JPG, JPEG, atau WEBP.')
    images = read_menu_images()
    old = images.get(str(menu_id), '')
    if old:
        old_path = os.path.join(app.static_folder, old.replace('..', '').lstrip('/'))
        if os.path.isfile(old_path):
            os.remove(old_path)
    new_name = f"{secure_filename(str(menu_id))}_{uuid.uuid4().hex[:10]}.{ext}"
    upload.save(os.path.join(UPLOAD_DIR, new_name))
    images[str(menu_id)] = f'uploads/{new_name}'
    with open(IMAGE_INDEX, 'w', encoding='utf-8') as f:
        json.dump(images, f, ensure_ascii=False, indent=2)

def remove_menu_image(menu_id):
    images = read_menu_images()
    old = images.pop(str(menu_id), None)
    if old:
        old_path = os.path.join(app.static_folder, old.replace('..', '').lstrip('/'))
        if os.path.isfile(old_path):
            os.remove(old_path)
        with open(IMAGE_INDEX, 'w', encoding='utf-8') as f:
            json.dump(images, f, ensure_ascii=False, indent=2)



WARUNG_UPLOAD_DIR = os.path.join(app.static_folder, 'uploads', 'warung')
WARUNG_IMAGE_INDEX = os.path.join(app.instance_path, 'warung_images.json')
os.makedirs(WARUNG_UPLOAD_DIR, exist_ok=True)

def read_warung_images():
    try:
        with open(WARUNG_IMAGE_INDEX, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def attach_warung_image(warung):
    if warung:
        warung['foto_warung'] = read_warung_images().get(str(warung.get('id_warung')), '')
    return warung

def save_warung_image(upload, warung_id):
    if not upload or not upload.filename:
        return
    filename = secure_filename(upload.filename)
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError('Format foto warung harus PNG, JPG, JPEG, atau WEBP.')
    images = read_warung_images()
    old = images.get(str(warung_id), '')
    if old:
        old_path = os.path.join(app.static_folder, old.replace('..', '').lstrip('/'))
        if os.path.isfile(old_path):
            os.remove(old_path)
    new_name = f"{secure_filename(str(warung_id))}_{uuid.uuid4().hex[:10]}.{ext}"
    upload.save(os.path.join(WARUNG_UPLOAD_DIR, new_name))
    images[str(warung_id)] = f'uploads/warung/{new_name}'
    with open(WARUNG_IMAGE_INDEX, 'w', encoding='utf-8') as f:
        json.dump(images, f, ensure_ascii=False, indent=2)

def remove_warung_image(warung_id):
    images = read_warung_images()
    old = images.pop(str(warung_id), None)
    if old:
        old_path = os.path.join(app.static_folder, old.replace('..', '').lstrip('/'))
        if os.path.isfile(old_path):
            os.remove(old_path)
        with open(WARUNG_IMAGE_INDEX, 'w', encoding='utf-8') as f:
            json.dump(images, f, ensure_ascii=False, indent=2)


def get_connection():
    return mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=int(os.getenv('DB_PORT', '3306')),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''),
        database=os.getenv('DB_NAME', 'sistem_pesanan_kantin'),
        autocommit=False,
    )


def query_all(sql, params=()):
    conn = get_connection(); cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params); return cur.fetchall()
    finally:
        cur.close(); conn.close()


def query_one(sql, params=()):
    rows = query_all(sql, params)
    return rows[0] if rows else None


def execute(sql, params=(), many=False):
    conn = get_connection(); cur = conn.cursor()
    try:
        if many: cur.executemany(sql, params)
        else: cur.execute(sql, params)
        conn.commit(); return cur.lastrowid, cur.rowcount
    except Exception:
        conn.rollback(); raise
    finally:
        cur.close(); conn.close()


@app.template_filter('rupiah')
def rupiah(value):
    return 'Rp' + format(Decimal(str(value or 0)), ',.0f').replace(',', '.')


def login_required(role=None):
    def decorator(fn):
        from functools import wraps
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not session.get('user_id'):
                flash('Silakan masuk terlebih dahulu.', 'error')
                return redirect(url_for('login_mahasiswa' if role == 'mahasiswa' else 'login_penjual'))
            if role and session.get('role') != role:
                flash('Anda tidak memiliki akses ke halaman tersebut.', 'error')
                return redirect(url_for('home'))
            return fn(*args, **kwargs)
        return wrapped
    return decorator


def current_seller_id(): return session.get('user_id') if session.get('role') == 'penjual' else None

def current_student_id(): return session.get('user_id') if session.get('role') == 'mahasiswa' else None


def make_id(prefix): return prefix + uuid.uuid4().hex[:8].upper()


@app.route('/')
def home():
    if session.get('role') == 'penjual': return redirect(url_for('dashboard_penjual'))
    if session.get('role') == 'mahasiswa': return redirect(url_for('beranda'))
    return redirect(url_for('login_mahasiswa'))


@app.route('/penjual/login', methods=['GET', 'POST'])
def login_penjual():
    if request.method == 'POST':
        uid = request.form.get('id_penjual', '').strip()
        password = request.form.get('password', '')
        user = query_one('SELECT * FROM PENJUAL WHERE id_penjual=%s', (uid,))
        if user and (check_password_hash(user['password'], password) if user['password'].startswith('scrypt:') or user['password'].startswith('pbkdf2:') else user['password'] == password):
            session.clear(); session.update(user_id=user['id_penjual'], user_name=user['nama_penjual'], role='penjual')
            flash('Berhasil masuk sebagai penjual.', 'success'); return redirect(url_for('dashboard_penjual'))
        flash('ID penjual atau password tidak sesuai.', 'error')
    return render_template('auth.html', role='penjual', title='Login Penjual')


@app.route('/penjual/daftar', methods=['GET', 'POST'])
def daftar_penjual():
    if request.method == 'POST':
        uid = request.form.get('id_penjual', '').strip()
        nama = request.form.get('nama_penjual', '').strip()
        password = request.form.get('password', '')

        if not uid or not nama or len(password) < 6:
            flash('Lengkapi semua data. Password minimal 6 karakter.', 'error')
        elif query_one('SELECT id_penjual FROM PENJUAL WHERE id_penjual=%s', (uid,)):
            flash('ID penjual sudah terdaftar. Silakan gunakan ID lain.', 'error')
        else:
            execute(
                'INSERT INTO PENJUAL (id_penjual,nama_penjual,password) VALUES (%s,%s,%s)',
                (uid, nama, generate_password_hash(password))
            )
            execute(
                'INSERT INTO WARUNG (id_warung,id_penjual,nama_warung,deskripsi) VALUES (%s,%s,%s,%s)',
                (make_id('W'), uid, nama, 'Menyediakan makanan dan minuman kantin')
            )
            session.clear()
            session.update(user_id=uid, user_name=nama, role='penjual')
            flash('Akun penjual berhasil dibuat.', 'success')
            return redirect(url_for('dashboard_penjual'))

    return render_template('auth.html', role='penjual', title='Daftar Penjual', register=True)


@app.route('/mahasiswa/login', methods=['GET', 'POST'])
def login_mahasiswa():
    if request.method == 'POST':
        uid = request.form.get('id_mahasiswa', '').strip(); password = request.form.get('password', '')
        user = query_one('SELECT * FROM MAHASISWA WHERE id_mahasiswa=%s', (uid,))
        if user and (check_password_hash(user['password'], password) if user['password'].startswith('scrypt:') or user['password'].startswith('pbkdf2:') else user['password'] == password):
            session.clear(); session.update(user_id=user['id_mahasiswa'], user_name=user['nama_mahasiswa'], role='mahasiswa')
            flash('Selamat datang di KantinKu!', 'success'); return redirect(url_for('beranda'))
        flash('ID mahasiswa atau password tidak sesuai.', 'error')
    return render_template('auth.html', role='mahasiswa', title='Login Mahasiswa')


@app.route('/mahasiswa/daftar', methods=['GET', 'POST'])
def daftar_mahasiswa():
    if request.method == 'POST':
        uid = request.form.get('id_mahasiswa', '').strip(); nama = request.form.get('nama_mahasiswa', '').strip(); password = request.form.get('password', '')
        if not uid or not nama or len(password) < 6:
            flash('Lengkapi semua data. Password minimal 6 karakter.', 'error')
        elif query_one('SELECT id_mahasiswa FROM MAHASISWA WHERE id_mahasiswa=%s', (uid,)):
            flash('ID mahasiswa sudah terdaftar.', 'error')
        else:
            execute('INSERT INTO MAHASISWA (id_mahasiswa,nama_mahasiswa,password) VALUES (%s,%s,%s)', (uid,nama,generate_password_hash(password)))
            session.clear(); session.update(user_id=uid,user_name=nama,role='mahasiswa')
            flash('Akun berhasil dibuat.', 'success'); return redirect(url_for('beranda'))
    return render_template('auth.html', role='mahasiswa', title='Daftar Mahasiswa', register=True)


@app.route('/webhooks/qris', methods=['POST'])
def qris_webhook():
    """Generic payment-provider callback. Configure the provider to send paid events here."""
    secret = os.getenv('QRIS_WEBHOOK_SECRET', '')
    supplied = request.headers.get('X-QRIS-Webhook-Secret', '')
    if not secret or not hmac.compare_digest(secret, supplied):
        return jsonify({'ok': False, 'message': 'Unauthorized webhook'}), 401
    payload = request.get_json(silent=True) or {}
    order_id = str(payload.get('order_id', '')).strip()
    payment_status = str(payload.get('status', '')).lower()
    if not order_id or payment_status not in ('paid', 'success', 'settlement'):
        return jsonify({'ok': False, 'message': 'Event belum menunjukkan pembayaran berhasil'}), 400
    payment = query_one('SELECT id_pembayaran, metode, status_pembayaran FROM PEMBAYARAN WHERE id_pesanan=%s', (order_id,))
    if not payment or payment['metode'].lower() != 'qris':
        return jsonify({'ok': False, 'message': 'Transaksi QRIS tidak ditemukan'}), 404
    execute("UPDATE PEMBAYARAN SET status_pembayaran='berhasil', tanggal_bayar=NOW() WHERE id_pesanan=%s", (order_id,))
    execute("UPDATE PESANAN SET status='dibayar' WHERE id_pesanan=%s AND status='menunggu pembayaran'", (order_id,))
    return jsonify({'ok': True, 'order_id': order_id, 'status_pembayaran': 'berhasil'})


@app.route('/logout')
def logout():
    session.clear(); flash('Anda telah keluar dari akun.', 'success'); return redirect(url_for('login_mahasiswa'))



@app.route('/penjual/profil', methods=['GET', 'POST'])
@login_required('penjual')
def profil_penjual():
    sid = current_seller_id()
    seller = query_one('SELECT id_penjual, nama_penjual FROM PENJUAL WHERE id_penjual=%s', (sid,))
    warung = query_one('SELECT * FROM WARUNG WHERE id_penjual=%s LIMIT 1', (sid,))
    if not warung:
        wid = make_id('W')
        default_name = seller['nama_penjual'] if seller else session.get('user_name', 'Warung Kantin')
        execute(
            'INSERT INTO WARUNG (id_warung,id_penjual,nama_warung,deskripsi) VALUES (%s,%s,%s,%s)',
            (wid, sid, default_name, 'Menyediakan makanan dan minuman kantin')
        )
        warung = query_one('SELECT * FROM WARUNG WHERE id_warung=%s', (wid,))

    if request.method == 'POST':
        action = request.form.get('action', 'update')
        if action == 'remove_photo':
            remove_warung_image(warung['id_warung'])
            flash('Foto tampilan warung berhasil dihapus.', 'success')
            return redirect(url_for('profil_penjual'))

        nama_penjual = request.form.get('nama_penjual', '').strip()
        nama_warung = request.form.get('nama_warung', '').strip()
        deskripsi = request.form.get('deskripsi', '').strip()

        if not nama_penjual or not nama_warung:
            flash('Nama penjual dan nama warung wajib diisi.', 'error')
        else:
            try:
                execute('UPDATE PENJUAL SET nama_penjual=%s WHERE id_penjual=%s', (nama_penjual, sid))
                execute(
                    'UPDATE WARUNG SET nama_warung=%s, deskripsi=%s WHERE id_warung=%s AND id_penjual=%s',
                    (nama_warung, deskripsi, warung['id_warung'], sid)
                )
                save_warung_image(request.files.get('foto_warung'), warung['id_warung'])
                session['user_name'] = nama_penjual
                flash('Profil penjual dan tampilan warung berhasil diperbarui.', 'success')
                return redirect(url_for('profil_penjual'))
            except ValueError as exc:
                flash(str(exc), 'error')

    warung = attach_warung_image(warung)
    menu_count_row = query_one('SELECT COUNT(*) total FROM MENU WHERE id_warung=%s', (warung['id_warung'],))
    menu_count = menu_count_row['total'] if menu_count_row else 0
    return render_template('seller_profile.html', seller=seller, warung=warung, menu_count=menu_count)


@app.route('/penjual/dashboard')
@login_required('penjual')
def dashboard_penjual():
    sid = current_seller_id()
    stats = query_one("SELECT COUNT(*) total_pesanan, SUM(status='menunggu pembayaran') menunggu, SUM(status='diproses') diproses, SUM(status='siap diambil') siap FROM PESANAN WHERE id_penjual=%s AND DATE(tanggal)=CURDATE()", (sid,)) or {}
    income = query_one("SELECT COALESCE(SUM(pb.total_bayar),0) total FROM PEMBAYARAN pb JOIN PESANAN p ON p.id_pesanan=pb.id_pesanan WHERE p.id_penjual=%s AND DATE(pb.tanggal_bayar)=CURDATE() AND pb.status_pembayaran='berhasil'", (sid,))
    latest = query_all("SELECT p.*, m.nama_mahasiswa FROM PESANAN p JOIN MAHASISWA m ON m.id_mahasiswa=p.id_mahasiswa WHERE p.id_penjual=%s ORDER BY p.tanggal DESC LIMIT 6", (sid,))
    return render_template('seller_dashboard.html', stats=stats, income=income['total'] if income else 0, latest=latest)


@app.route('/penjual/pesanan')
@login_required('penjual')
def daftar_pesanan():
    status = request.args.get('status','').strip(); keyword = request.args.get('q','').strip(); sid=current_seller_id()
    sql = "SELECT p.*, m.nama_mahasiswa FROM PESANAN p JOIN MAHASISWA m ON m.id_mahasiswa=p.id_mahasiswa WHERE p.id_penjual=%s"; params=[sid]
    if status: sql += ' AND p.status=%s'; params.append(status)
    if keyword: sql += ' AND (p.id_pesanan LIKE %s OR m.nama_mahasiswa LIKE %s)'; params += [f'%{keyword}%',f'%{keyword}%']
    sql += ' ORDER BY p.tanggal ASC'
    orders=query_all(sql,tuple(params))
    return render_template('orders.html', orders=orders, status=status, keyword=keyword)


@app.route('/penjual/pesanan/<id_pesanan>')
@login_required('penjual')
def detail_pesanan(id_pesanan):
    order=query_one("SELECT p.*,m.nama_mahasiswa FROM PESANAN p JOIN MAHASISWA m ON m.id_mahasiswa=p.id_mahasiswa WHERE p.id_pesanan=%s AND p.id_penjual=%s",(id_pesanan,current_seller_id()))
    if not order: flash('Pesanan tidak ditemukan.','error'); return redirect(url_for('daftar_pesanan'))
    items=query_all('SELECT d.*,m.nama_menu,m.harga FROM DETAIL_PESANAN d JOIN MENU m ON m.id_menu=d.id_menu WHERE d.id_pesanan=%s',(id_pesanan,))
    payment=query_one('SELECT * FROM PEMBAYARAN WHERE id_pesanan=%s',(id_pesanan,))
    return render_template('order_detail.html',order=order,items=items,payment=payment)


@app.route('/penjual/pesanan/<id_pesanan>/pembayaran', methods=['POST'])
@login_required('penjual')
def konfirmasi_pembayaran(id_pesanan):
    order=query_one('SELECT * FROM PESANAN WHERE id_pesanan=%s AND id_penjual=%s',(id_pesanan,current_seller_id()))
    if not order: flash('Pesanan tidak ditemukan.','error'); return redirect(url_for('daftar_pesanan'))
    status=request.form.get('status_pembayaran','menunggu')
    if status not in ('berhasil','menunggu','gagal'): status='menunggu'
    payment=query_one('SELECT id_pembayaran FROM PEMBAYARAN WHERE id_pesanan=%s',(id_pesanan,))
    if payment:
        execute('UPDATE PEMBAYARAN SET status_pembayaran=%s, tanggal_bayar=IF(%s="berhasil",NOW(),tanggal_bayar) WHERE id_pesanan=%s',(status,status,id_pesanan))
    else:
        execute('INSERT INTO PEMBAYARAN (id_pembayaran,id_pesanan,metode,total_bayar,tanggal_bayar,status_pembayaran) VALUES (%s,%s,%s,%s,IF(%s="berhasil",NOW(),NULL),%s)',(make_id('BY'),id_pesanan,request.form.get('metode','tunai'),order['total'],status,status))
    if status=='berhasil': execute("UPDATE PESANAN SET status='dibayar' WHERE id_pesanan=%s AND status='menunggu pembayaran'",(id_pesanan,))
    flash('Status pembayaran berhasil diperbarui.','success'); return redirect(url_for('detail_pesanan',id_pesanan=id_pesanan))


@app.route('/penjual/pesanan/<id_pesanan>/status', methods=['POST'])
@login_required('penjual')
def ubah_status_pesanan(id_pesanan):
    order=query_one('SELECT * FROM PESANAN WHERE id_pesanan=%s AND id_penjual=%s',(id_pesanan,current_seller_id()))
    new=request.form.get('status','')
    allowed={'dibayar','diproses','siap diambil','selesai'}
    if not order or new not in allowed: flash('Perubahan status tidak valid.','error')
    elif new in ('diproses','siap diambil','selesai') and order['status'] not in ('dibayar','diproses','siap diambil','selesai'):
        flash('Pembayaran harus berhasil sebelum pesanan diproses.','error')
    else:
        execute('UPDATE PESANAN SET status=%s WHERE id_pesanan=%s',(new,id_pesanan)); flash('Status pesanan diperbarui.','success')
    return redirect(url_for('detail_pesanan',id_pesanan=id_pesanan))


@app.route('/penjual/menu', methods=['GET','POST'])
@login_required('penjual')
def kelola_menu():
    sid = current_seller_id()
    if request.method == 'POST':
        action = request.form.get('action')
        mid = request.form.get('id_menu', '').strip()
        name = request.form.get('nama_menu', '').strip()
        try:
            price = Decimal(request.form.get('harga', '0'))
            stock = int(request.form.get('stok', '0'))
        except Exception:
            price, stock = Decimal('0'), -1
        try:
            if action == 'delete':
                try:
                    execute('DELETE FROM MENU WHERE id_menu=%s AND id_penjual=%s', (mid, sid))
                    remove_menu_image(mid)
                    flash('Menu berhasil dihapus.', 'success')
                except mysql.connector.IntegrityError:
                    flash('Menu sudah tercatat pada transaksi sehingga tidak dapat dihapus. Ubah stok menjadi 0 sebagai gantinya.', 'error')
            elif not name or price <= 0 or stock < 0:
                flash('Nama menu wajib diisi, harga harus lebih dari nol, dan stok tidak boleh negatif.', 'error')
            elif action == 'edit':
                execute('UPDATE MENU SET nama_menu=%s,harga=%s,stok=%s WHERE id_menu=%s AND id_penjual=%s', (name, price, stock, mid, sid))
                save_menu_image(request.files.get('foto_menu'), mid)
                flash('Menu berhasil diperbarui.', 'success')
            else:
                mid = make_id('MN')
                warung = query_one('SELECT id_warung FROM WARUNG WHERE id_penjual=%s LIMIT 1', (sid,))
                if not warung:
                    wid = make_id('W')
                    execute('INSERT INTO WARUNG (id_warung,id_penjual,nama_warung,deskripsi) VALUES (%s,%s,%s,%s)', (wid, sid, session.get('user_name', 'Warung Kantin'), 'Menyediakan makanan dan minuman'))
                else:
                    wid = warung['id_warung']
                execute('INSERT INTO MENU (id_menu,id_penjual,id_warung,nama_menu,harga,stok) VALUES (%s,%s,%s,%s,%s,%s)', (mid, sid, wid, name, price, stock))
                save_menu_image(request.files.get('foto_menu'), mid)
                flash('Menu berhasil ditambahkan.', 'success')
        except ValueError as exc:
            flash(str(exc), 'error')
        return redirect(url_for('kelola_menu'))
    menus = [attach_menu_image(m) for m in query_all('SELECT * FROM MENU WHERE id_penjual=%s ORDER BY nama_menu', (sid,))]
    return render_template('manage_menu.html', menus=menus)


@app.route('/penjual/laporan')
@login_required('penjual')
def laporan():
    start=request.args.get('mulai',date.today().replace(day=1).isoformat()); end=request.args.get('akhir',date.today().isoformat()); sid=current_seller_id()
    if start>end: flash('Tanggal awal tidak boleh melewati tanggal akhir.','error'); start,end=end,start
    summary=query_one("SELECT COUNT(*) jumlah_transaksi, COALESCE(SUM(CASE WHEN pb.status_pembayaran='berhasil' THEN pb.total_bayar ELSE 0 END),0) pendapatan FROM PESANAN p LEFT JOIN PEMBAYARAN pb ON pb.id_pesanan=p.id_pesanan WHERE p.id_penjual=%s AND DATE(p.tanggal) BETWEEN %s AND %s",(sid,start,end))
    methods=query_all("SELECT pb.metode,COUNT(*) jumlah,COALESCE(SUM(pb.total_bayar),0) total FROM PEMBAYARAN pb JOIN PESANAN p ON p.id_pesanan=pb.id_pesanan WHERE p.id_penjual=%s AND DATE(p.tanggal) BETWEEN %s AND %s AND pb.status_pembayaran='berhasil' GROUP BY pb.metode",(sid,start,end))
    top=query_all("SELECT m.nama_menu,SUM(d.jumlah) terjual FROM DETAIL_PESANAN d JOIN MENU m ON m.id_menu=d.id_menu JOIN PESANAN p ON p.id_pesanan=d.id_pesanan WHERE p.id_penjual=%s AND DATE(p.tanggal) BETWEEN %s AND %s GROUP BY m.id_menu,m.nama_menu ORDER BY terjual DESC LIMIT 5",(sid,start,end))
    hourly=query_all("SELECT HOUR(p.tanggal) jam,COUNT(*) jumlah FROM PESANAN p WHERE p.id_penjual=%s AND DATE(p.tanggal) BETWEEN %s AND %s GROUP BY HOUR(p.tanggal) ORDER BY jam",(sid,start,end))
    return render_template('reports.html',summary=summary,methods=methods,top=top,hourly=hourly,start=start,end=end)


@app.route('/mahasiswa/beranda')
@login_required('mahasiswa')
def beranda():
    keyword = request.args.get('q', '').strip()
    sql = '''
        SELECT w.*, p.nama_penjual,
               COUNT(CASE WHEN m.stok > 0 THEN m.id_menu END) AS jumlah_menu
        FROM WARUNG w
        JOIN PENJUAL p ON p.id_penjual = w.id_penjual
        LEFT JOIN MENU m ON m.id_warung = w.id_warung
    '''
    params = []
    if keyword:
        sql += ' WHERE w.nama_warung LIKE %s OR w.deskripsi LIKE %s OR p.nama_penjual LIKE %s'
        params.extend([f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'])
    sql += ' GROUP BY w.id_warung, w.id_penjual, w.nama_warung, w.deskripsi, p.nama_penjual ORDER BY w.nama_warung'
    warungs = [attach_warung_image(w) for w in query_all(sql, tuple(params))]
    return render_template('student_home.html', warungs=warungs, keyword=keyword)


@app.route('/mahasiswa/warung/<id_warung>')
@login_required('mahasiswa')
def warung_menu(id_warung):
    warung = query_one(
        'SELECT w.*, p.nama_penjual FROM WARUNG w JOIN PENJUAL p ON p.id_penjual = w.id_penjual WHERE w.id_warung = %s',
        (id_warung,)
    )
    if not warung:
        flash('Warung tidak ditemukan.', 'error')
        return redirect(url_for('beranda'))
    keyword = request.args.get('q', '').strip()
    sql = '''
        SELECT m.*, p.nama_penjual, w.nama_warung
        FROM MENU m
        JOIN PENJUAL p ON p.id_penjual = m.id_penjual
        JOIN WARUNG w ON w.id_warung = m.id_warung
        WHERE m.id_warung = %s AND m.stok > 0
    '''
    params = [id_warung]
    if keyword:
        sql += ' AND m.nama_menu LIKE %s'
        params.append(f'%{keyword}%')
    menus = [attach_menu_image(m) for m in query_all(sql + ' ORDER BY m.nama_menu', tuple(params))]
    return render_template('warung_menu.html', warung=attach_warung_image(warung), menus=menus, keyword=keyword)


@app.route('/mahasiswa/menu/<id_menu>')
@login_required('mahasiswa')
def detail_menu(id_menu):
    menu = query_one(
        'SELECT m.*, p.nama_penjual, w.nama_warung FROM MENU m JOIN PENJUAL p ON p.id_penjual = m.id_penjual LEFT JOIN WARUNG w ON w.id_warung = m.id_warung WHERE m.id_menu = %s',
        (id_menu,)
    )
    if not menu: flash('Menu tidak ditemukan.', 'error'); return redirect(url_for('beranda'))
    return render_template('menu_detail.html', menu=attach_menu_image(menu))


def cart_items():
    cart=session.get('cart',{}); result=[]
    for mid,qty in cart.items():
        item=query_one('SELECT * FROM MENU WHERE id_menu=%s',(mid,))
        if item and int(qty)>0: item=attach_menu_image(item); item['jumlah']=int(qty); item['subtotal']=Decimal(str(item['harga']))*int(qty); result.append(item)
    return result


@app.route('/mahasiswa/keranjang')
@login_required('mahasiswa')
def keranjang():
    items=cart_items(); total=sum((x['subtotal'] for x in items),Decimal('0'))
    return render_template('cart.html',items=items,total=total)


@app.route('/mahasiswa/keranjang/tambah/<id_menu>', methods=['POST'])
@login_required('mahasiswa')
def tambah_keranjang(id_menu):
    menu=query_one('SELECT * FROM MENU WHERE id_menu=%s',(id_menu,))
    try: qty=int(request.form.get('jumlah','1'))
    except ValueError: qty=0
    if not menu or qty<1 or qty>menu['stok']: flash('Jumlah tidak valid atau melebihi stok.','error')
    else:
        cart=session.get('cart',{}); new_qty=int(cart.get(id_menu,0))+qty
        if new_qty>menu['stok']: flash('Jumlah di keranjang melebihi stok tersedia.','error')
        else: cart[id_menu]=new_qty; session['cart']=cart; flash('Menu ditambahkan ke keranjang.','success')
    return redirect(request.referrer or url_for('beranda'))


@app.route('/mahasiswa/keranjang/update', methods=['POST'])
@login_required('mahasiswa')
def update_keranjang():
    cart=session.get('cart',{})
    for mid in list(cart):
        try: qty=int(request.form.get(mid,'0'))
        except ValueError: qty=0
        menu=query_one('SELECT stok FROM MENU WHERE id_menu=%s',(mid,))
        if qty<=0: cart.pop(mid,None)
        elif menu: cart[mid]=min(qty,menu['stok'])
    session['cart']=cart; flash('Keranjang diperbarui.','success'); return redirect(url_for('keranjang'))


@app.route('/mahasiswa/keranjang/hapus/<id_menu>', methods=['POST'])
@login_required('mahasiswa')
def hapus_keranjang(id_menu):
    cart=session.get('cart',{}); cart.pop(id_menu,None); session['cart']=cart; return redirect(url_for('keranjang'))


@app.route('/mahasiswa/checkout', methods=['GET','POST'])
@login_required('mahasiswa')
def checkout():
    items=cart_items(); total=sum((x['subtotal'] for x in items),Decimal('0'))
    if not items: flash('Keranjang masih kosong.','error'); return redirect(url_for('beranda'))
    if request.method=='POST':
        method=request.form.get('metode','tunai').lower()
        if method not in ('tunai','qris'): flash('Metode pembayaran tidak tersedia.','error'); return redirect(url_for('checkout'))
        warung_ids={x['id_warung'] for x in items}
        seller_ids={x['id_penjual'] for x in items}
        if len(warung_ids)>1 or len(seller_ids)>1: flash('Untuk saat ini, satu pesanan hanya dapat berasal dari satu warung. Pisahkan menu dari warung yang berbeda.','error'); return redirect(url_for('keranjang'))
        conn=get_connection(); cur=conn.cursor()
        try:
            # Validasi ulang stok dan simpan seluruh transaksi dalam satu transaksi database.
            for item in items:
                cur.execute('SELECT stok FROM MENU WHERE id_menu=%s FOR UPDATE',(item['id_menu'],)); row=cur.fetchone()
                if not row or row[0]<item['jumlah']: raise ValueError('Stok salah satu menu tidak lagi mencukupi.')
            oid=make_id('PS'); sid=next(iter(seller_ids)); wid=next(iter(warung_ids))
            cur.execute("INSERT INTO PESANAN (id_pesanan,id_mahasiswa,id_penjual,id_warung,tanggal,total,status) VALUES (%s,%s,%s,%s,NOW(),%s,'menunggu pembayaran')",(oid,current_student_id(),sid,wid,total))
            for item in items:
                cur.execute('INSERT INTO DETAIL_PESANAN (id_detail,id_pesanan,id_menu,jumlah,subtotal) VALUES (%s,%s,%s,%s,%s)',(make_id('DT'),oid,item['id_menu'],item['jumlah'],item['subtotal']))
                cur.execute('UPDATE MENU SET stok=stok-%s WHERE id_menu=%s',(item['jumlah'],item['id_menu']))
            cur.execute('INSERT INTO PEMBAYARAN (id_pembayaran,id_pesanan,metode,total_bayar,tanggal_bayar,status_pembayaran) VALUES (%s,%s,%s,%s,NULL,%s)',(make_id('BY'),oid,method,total,'menunggu'))
            conn.commit(); session['cart']={};
            if method == 'qris': flash('Pesanan dibuat. Pembayaran QRIS akan otomatis terkonfirmasi setelah payment gateway mengirim notifikasi pembayaran berhasil.','success')
            else: flash('Pesanan berhasil dibuat. Silakan bayar tunai kepada penjual.','success')
            return redirect(url_for('status_pesanan',id_pesanan=oid))
        except Exception as exc:
            conn.rollback(); flash(str(exc) if isinstance(exc,ValueError) else 'Pesanan gagal disimpan. Periksa koneksi database.','error')
        finally: cur.close(); conn.close()
    return render_template('checkout.html',items=items,total=total)


@app.route('/mahasiswa/pesanan/<id_pesanan>')
@login_required('mahasiswa')
def status_pesanan(id_pesanan):
    order=query_one("SELECT p.*,pb.metode,pb.status_pembayaran,pb.total_bayar FROM PESANAN p LEFT JOIN PEMBAYARAN pb ON pb.id_pesanan=p.id_pesanan WHERE p.id_pesanan=%s AND p.id_mahasiswa=%s",(id_pesanan,current_student_id()))
    if not order: flash('Pesanan tidak ditemukan.','error'); return redirect(url_for('riwayat_pesanan'))
    items=query_all('SELECT d.*,m.nama_menu FROM DETAIL_PESANAN d JOIN MENU m ON m.id_menu=d.id_menu WHERE d.id_pesanan=%s',(id_pesanan,))
    return render_template('student_order.html',order=order,items=items)


@app.route('/mahasiswa/pesanan/<id_pesanan>/diambil', methods=['POST'])
@login_required('mahasiswa')
def konfirmasi_diambil(id_pesanan):
    order=query_one('SELECT * FROM PESANAN WHERE id_pesanan=%s AND id_mahasiswa=%s',(id_pesanan,current_student_id()))
    if order and order['status']=='siap diambil':
        # Sesuai panduan, penjual yang menetapkan status selesai setelah menyerahkan pesanan.
        flash('Silakan tunjukkan nomor pesanan kepada penjual. Penjual akan menandai pesanan selesai setelah diserahkan.','success')
    else: flash('Pesanan belum berstatus siap diambil.','error')
    return redirect(url_for('status_pesanan',id_pesanan=id_pesanan))


@app.route('/mahasiswa/profil')
@login_required('mahasiswa')
def profil():
    student=query_one('SELECT id_mahasiswa,nama_mahasiswa FROM MAHASISWA WHERE id_mahasiswa=%s',(current_student_id(),))
    history=query_all('SELECT * FROM PESANAN WHERE id_mahasiswa=%s ORDER BY tanggal DESC LIMIT 20',(current_student_id(),))
    return render_template('profile.html',student=student,history=history)


@app.route('/mahasiswa/riwayat')
@login_required('mahasiswa')
def riwayat_pesanan():
    history=query_all('SELECT * FROM PESANAN WHERE id_mahasiswa=%s ORDER BY tanggal DESC',(current_student_id(),))
    return render_template('history.html',history=history)


@app.errorhandler(mysql.connector.Error)
def database_error(error):
    app.logger.exception('Database error: %s', error)
    return render_template('error.html', message='Tidak dapat mengakses database. Pastikan MySQL aktif, database sudah diimpor, dan konfigurasi .env benar.'), 500


if __name__ == '__main__':
    app.run(debug=True)
