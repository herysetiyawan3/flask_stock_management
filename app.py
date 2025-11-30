from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from datetime import datetime
import json
import os
from collections import defaultdict
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# Data storage files
BARANG_FILE = 'data/barang.json'
TRANSAKSI_FILE = 'data/transaksi.json'

# Ensure data directory exists
os.makedirs('data', exist_ok=True)


# Template filters
@app.template_filter('datetime')
def datetime_filter(value):
    """Format datetime string to readable format"""
    try:
        dt = datetime.fromisoformat(value)
        return dt.strftime('%d/%m/%Y %H:%M')
    except:
        return value


@app.template_filter('datetime_long')
def datetime_long_filter(value):
    """Format datetime string to long readable format"""
    try:
        dt = datetime.fromisoformat(value)
        return dt.strftime('%d %B %Y, %H:%M:%S')
    except:
        return value


class Barang:
    def __init__(self, sku, nama, harga, stok):
        self.sku = sku
        self.nama = nama
        self.harga = float(harga)
        self.stok = int(stok)
        self.left = None
        self.right = None

    def to_dict(self):
        return {
            'sku': self.sku,
            'nama': self.nama,
            'harga': self.harga,
            'stok': self.stok
        }

    @staticmethod
    def from_dict(data):
        return Barang(data['sku'], data['nama'], data['harga'], data['stok'])


class Transaksi:
    def __init__(self, konsumen, sku, jumlah_beli, subtotal, timestamp=None):
        self.konsumen = konsumen
        self.sku = sku
        self.jumlah_beli = int(jumlah_beli)
        self.subtotal = float(subtotal)
        self.timestamp = timestamp or datetime.now().isoformat()

    def to_dict(self):
        return {
            'konsumen': self.konsumen,
            'sku': self.sku,
            'jumlah_beli': self.jumlah_beli,
            'subtotal': self.subtotal,
            'timestamp': self.timestamp
        }

    @staticmethod
    def from_dict(data):
        return Transaksi(
            data['konsumen'],
            data['sku'],
            data['jumlah_beli'],
            data['subtotal'],
            data.get('timestamp')
        )


class Aplikasi:
    def __init__(self):
        self.barang_bst = None
        self.transaksi_list = []
        self.load_data()

    def create_bst_node(self, sku, nama, harga, stok):
        return Barang(sku, nama, harga, stok)

    def insert_bst_node(self, node, sku, nama, harga, stok):
        if sku < node.sku:
            if node.left is None:
                node.left = self.create_bst_node(sku, nama, harga, stok)
            else:
                self.insert_bst_node(node.left, sku, nama, harga, stok)
        else:
            if node.right is None:
                node.right = self.create_bst_node(sku, nama, harga, stok)
            else:
                self.insert_bst_node(node.right, sku, nama, harga, stok)

    def find_barang(self, node, sku):
        if node is None or node.sku == sku:
            return node
        elif sku < node.sku:
            return self.find_barang(node.left, sku)
        else:
            return self.find_barang(node.right, sku)

    def find_min_node(self, node):
        while node.left is not None:
            node = node.left
        return node

    def delete_bst_node(self, node, sku):
        if node is None:
            return node
        
        if sku < node.sku:
            node.left = self.delete_bst_node(node.left, sku)
        elif sku > node.sku:
            node.right = self.delete_bst_node(node.right, sku)
        else:
            if node.left is None:
                return node.right
            elif node.right is None:
                return node.left
            
            temp = self.find_min_node(node.right)
            node.sku = temp.sku
            node.nama = temp.nama
            node.harga = temp.harga
            node.stok = temp.stok
            node.right = self.delete_bst_node(node.right, temp.sku)
        
        return node

    def get_all_barang(self):
        result = []
        self._inorder_traversal(self.barang_bst, result)
        return result

    def _inorder_traversal(self, node, result):
        if node is not None:
            self._inorder_traversal(node.left, result)
            result.append(node)
            self._inorder_traversal(node.right, result)

    def search_by_nama(self, query):
        all_barang = self.get_all_barang()
        query_lower = query.lower()
        return [b for b in all_barang if query_lower in b.nama.lower()]

    def save_data(self):
        # Save BST to list
        barang_list = []
        for barang in self.get_all_barang():
            barang_list.append(barang.to_dict())
        
        with open(BARANG_FILE, 'w', encoding='utf-8') as f:
            json.dump(barang_list, f, indent=2, ensure_ascii=False)
        
        # Save transactions
        transaksi_list = [t.to_dict() for t in self.transaksi_list]
        with open(TRANSAKSI_FILE, 'w', encoding='utf-8') as f:
            json.dump(transaksi_list, f, indent=2, ensure_ascii=False)

    def load_data(self):
        # Load barang
        if os.path.exists(BARANG_FILE):
            try:
                with open(BARANG_FILE, 'r', encoding='utf-8') as f:
                    barang_list = json.load(f)
                    for data in barang_list:
                        if self.barang_bst is None:
                            self.barang_bst = Barang.from_dict(data)
                        else:
                            self.insert_bst_node(
                                self.barang_bst,
                                data['sku'],
                                data['nama'],
                                data['harga'],
                                data['stok']
                            )
            except Exception as e:
                print(f"Error loading barang: {e}")

        # Load transactions
        if os.path.exists(TRANSAKSI_FILE):
            try:
                with open(TRANSAKSI_FILE, 'r', encoding='utf-8') as f:
                    transaksi_list = json.load(f)
                    self.transaksi_list = [Transaksi.from_dict(t) for t in transaksi_list]
            except Exception as e:
                print(f"Error loading transaksi: {e}")

    def get_statistics(self):
        stats = {
            'total_pendapatan': sum(t.subtotal for t in self.transaksi_list),
            'total_transaksi': len(self.transaksi_list),
            'total_barang': len(self.get_all_barang()),
            'barang_terlaris': self._get_barang_terlaris(),
            'konsumen_terbanyak': self._get_konsumen_terbanyak(),
            'stok_menipis': self._get_stok_menipis(threshold=10)
        }
        return stats

    def _get_barang_terlaris(self):
        sku_count = defaultdict(int)
        for transaksi in self.transaksi_list:
            sku_count[transaksi.sku] += transaksi.jumlah_beli
        
        if not sku_count:
            return []
        
        sorted_sku = sorted(sku_count.items(), key=lambda x: x[1], reverse=True)
        result = []
        for sku, total_jual in sorted_sku[:10]:
            barang = self.find_barang(self.barang_bst, sku)
            if barang:
                result.append({
                    'sku': sku,
                    'nama': barang.nama,
                    'total_jual': total_jual
                })
        return result

    def _get_konsumen_terbanyak(self):
        konsumen_count = defaultdict(int)
        konsumen_total = defaultdict(float)
        for transaksi in self.transaksi_list:
            konsumen_count[transaksi.konsumen] += 1
            konsumen_total[transaksi.konsumen] += transaksi.subtotal
        
        if not konsumen_count:
            return []
        
        sorted_konsumen = sorted(
            konsumen_count.items(),
            key=lambda x: x[1],
            reverse=True
        )
        result = []
        for konsumen, count in sorted_konsumen[:10]:
            result.append({
                'nama': konsumen,
                'jumlah_transaksi': count,
                'total_belanja': konsumen_total[konsumen]
            })
        return result

    def _get_stok_menipis(self, threshold=10):
        all_barang = self.get_all_barang()
        return [b for b in all_barang if b.stok < threshold]


# Initialize application
aplikasi = Aplikasi()


# Routes
@app.route('/')
def index():
    stats = aplikasi.get_statistics()
    return render_template('index.html', stats=stats)


@app.route('/barang')
def barang_list():
    all_barang = aplikasi.get_all_barang()
    return render_template('barang/list.html', barang_list=all_barang)


@app.route('/barang/tambah', methods=['GET', 'POST'])
def barang_tambah():
    if request.method == 'POST':
        sku = request.form.get('sku', '').strip()
        nama = request.form.get('nama', '').strip()
        harga = request.form.get('harga', '0')
        stok = request.form.get('stok', '0')

        # Validasi
        errors = []
        if not sku or len(sku) != 4 or not sku.isdigit():
            errors.append('SKU harus terdiri dari 4 digit angka')
        if not nama:
            errors.append('Nama barang tidak boleh kosong')
        try:
            harga = float(harga)
            if harga <= 0:
                errors.append('Harga harus lebih dari 0')
        except ValueError:
            errors.append('Harga harus berupa angka')
        try:
            stok = int(stok)
            if stok < 0:
                errors.append('Stok tidak boleh negatif')
        except ValueError:
            errors.append('Stok harus berupa angka')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('barang/tambah.html')

        # Cek apakah SKU sudah ada
        if aplikasi.barang_bst:
            existing = aplikasi.find_barang(aplikasi.barang_bst, sku)
            if existing:
                flash('SKU sudah terdaftar', 'danger')
                return render_template('barang/tambah.html')

        # Tambah barang
        if aplikasi.barang_bst is None:
            aplikasi.barang_bst = aplikasi.create_bst_node(sku, nama, harga, stok)
        else:
            aplikasi.insert_bst_node(aplikasi.barang_bst, sku, nama, harga, stok)
        
        aplikasi.save_data()
        flash('Barang berhasil ditambahkan', 'success')
        return redirect(url_for('barang_list'))

    return render_template('barang/tambah.html')


@app.route('/barang/<sku>')
def barang_detail(sku):
    barang = aplikasi.find_barang(aplikasi.barang_bst, sku)
    if not barang:
        flash('Barang tidak ditemukan', 'danger')
        return redirect(url_for('barang_list'))
    return render_template('barang/detail.html', barang=barang)


@app.route('/barang/<sku>/edit', methods=['GET', 'POST'])
def barang_edit(sku):
    barang = aplikasi.find_barang(aplikasi.barang_bst, sku)
    if not barang:
        flash('Barang tidak ditemukan', 'danger')
        return redirect(url_for('barang_list'))

    if request.method == 'POST':
        nama = request.form.get('nama', '').strip()
        harga = request.form.get('harga', '0')
        stok = request.form.get('stok', '0')

        errors = []
        if not nama:
            errors.append('Nama barang tidak boleh kosong')
        try:
            harga = float(harga)
            if harga <= 0:
                errors.append('Harga harus lebih dari 0')
        except ValueError:
            errors.append('Harga harus berupa angka')
        try:
            stok = int(stok)
            if stok < 0:
                errors.append('Stok tidak boleh negatif')
        except ValueError:
            errors.append('Stok harus berupa angka')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('barang/edit.html', barang=barang)

        barang.nama = nama
        barang.harga = harga
        barang.stok = stok
        aplikasi.save_data()
        flash('Barang berhasil diupdate', 'success')
        return redirect(url_for('barang_detail', sku=sku))

    return render_template('barang/edit.html', barang=barang)


@app.route('/barang/<sku>/restok', methods=['POST'])
def barang_restok(sku):
    barang = aplikasi.find_barang(aplikasi.barang_bst, sku)
    if not barang:
        flash('Barang tidak ditemukan', 'danger')
        return redirect(url_for('barang_list'))

    try:
        jumlah = int(request.form.get('jumlah', '0'))
        if jumlah == 0:
            flash('Jumlah tidak boleh 0', 'danger')
            return redirect(url_for('barang_detail', sku=sku))
        
        barang.stok += jumlah
        if barang.stok < 0:
            flash('Stok tidak boleh negatif', 'danger')
            barang.stok -= jumlah
            return redirect(url_for('barang_detail', sku=sku))
        
        aplikasi.save_data()
        flash(f'Stok berhasil diupdate. Stok sekarang: {barang.stok}', 'success')
    except ValueError:
        flash('Jumlah harus berupa angka', 'danger')

    return redirect(url_for('barang_detail', sku=sku))


@app.route('/barang/<sku>/hapus', methods=['POST'])
def barang_hapus(sku):
    barang = aplikasi.find_barang(aplikasi.barang_bst, sku)
    if not barang:
        flash('Barang tidak ditemukan', 'danger')
        return redirect(url_for('barang_list'))

    aplikasi.barang_bst = aplikasi.delete_bst_node(aplikasi.barang_bst, sku)
    aplikasi.save_data()
    flash('Barang berhasil dihapus', 'success')
    return redirect(url_for('barang_list'))


@app.route('/barang/cari', methods=['GET', 'POST'])
def barang_cari():
    if request.method == 'POST':
        query = request.form.get('query', '').strip()
        search_type = request.form.get('search_type', 'sku')
        
        if search_type == 'sku':
            barang = aplikasi.find_barang(aplikasi.barang_bst, query)
            results = [barang] if barang else []
        else:
            results = aplikasi.search_by_nama(query)
        
        return render_template('barang/cari.html', results=results, query=query, search_type=search_type)
    
    return render_template('barang/cari.html', results=[], query='', search_type='sku')


@app.route('/transaksi')
def transaksi_list():
    sort_by = request.args.get('sort', 'timestamp')
    order = request.args.get('order', 'desc')
    
    transaksi_list = aplikasi.transaksi_list.copy()
    
    if sort_by == 'subtotal':
        transaksi_list.sort(key=lambda x: x.subtotal, reverse=(order == 'desc'))
    elif sort_by == 'konsumen':
        transaksi_list.sort(key=lambda x: x.konsumen.lower(), reverse=(order == 'desc'))
    elif sort_by == 'timestamp':
        transaksi_list.sort(key=lambda x: x.timestamp, reverse=(order == 'desc'))
    
    return render_template('transaksi/list.html', transaksi_list=transaksi_list, sort_by=sort_by, order=order)


@app.route('/transaksi/tambah', methods=['GET', 'POST'])
def transaksi_tambah():
    if request.method == 'POST':
        konsumen = request.form.get('konsumen', '').strip()
        items = request.form.getlist('items[]')
        
        if not konsumen:
            flash('Nama konsumen tidak boleh kosong', 'danger')
            return render_template('transaksi/tambah.html', all_barang=aplikasi.get_all_barang())
        
        if not items:
            flash('Minimal harus ada 1 item', 'danger')
            return render_template('transaksi/tambah.html', all_barang=aplikasi.get_all_barang())

        errors = []
        transaksi_items = []
        
        for item in items:
            parts = item.split('|')
            if len(parts) != 2:
                continue
            sku, jumlah = parts[0], parts[1]
            
            try:
                jumlah = int(jumlah)
                if jumlah <= 0:
                    errors.append(f'Jumlah beli untuk SKU {sku} harus lebih dari 0')
                    continue
            except ValueError:
                errors.append(f'Jumlah beli untuk SKU {sku} harus berupa angka')
                continue
            
            barang = aplikasi.find_barang(aplikasi.barang_bst, sku)
            if not barang:
                errors.append(f'Barang dengan SKU {sku} tidak ditemukan')
                continue
            
            if barang.stok < jumlah:
                errors.append(f'Stok {barang.nama} tidak mencukupi (tersedia: {barang.stok})')
                continue
            
            transaksi_items.append((barang, jumlah))

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('transaksi/tambah.html', all_barang=aplikasi.get_all_barang())

        # Proses transaksi
        total_subtotal = 0
        for barang, jumlah in transaksi_items:
            subtotal = barang.harga * jumlah
            total_subtotal += subtotal
            barang.stok -= jumlah
            aplikasi.transaksi_list.append(
                Transaksi(konsumen, barang.sku, jumlah, subtotal)
            )
        
        aplikasi.save_data()
        flash(f'Transaksi berhasil! Total: Rp {total_subtotal:,.0f}', 'success')
        return redirect(url_for('transaksi_list'))

    all_barang = aplikasi.get_all_barang()
    return render_template('transaksi/tambah.html', all_barang=all_barang)


@app.route('/transaksi/filter', methods=['GET', 'POST'])
def transaksi_filter():
    if request.method == 'POST':
        filter_type = request.form.get('filter_type')
        query = request.form.get('query', '').strip()
        min_subtotal = request.form.get('min_subtotal', '0')
        max_subtotal = request.form.get('max_subtotal', '0')
        
        results = aplikasi.transaksi_list.copy()
        
        if filter_type == 'konsumen' and query:
            results = [t for t in results if query.lower() in t.konsumen.lower()]
        elif filter_type == 'subtotal':
            try:
                min_val = float(min_subtotal) if min_subtotal else 0
                max_val = float(max_subtotal) if max_subtotal else float('inf')
                results = [t for t in results if min_val <= t.subtotal <= max_val]
            except ValueError:
                flash('Range subtotal harus berupa angka', 'danger')
        
        return render_template('transaksi/filter.html', results=results, filter_type=filter_type, query=query, min_subtotal=min_subtotal, max_subtotal=max_subtotal)
    
    return render_template('transaksi/filter.html', results=[], filter_type='konsumen', query='', min_subtotal='', max_subtotal='')


@app.route('/laporan')
def laporan():
    stats = aplikasi.get_statistics()
    return render_template('laporan/index.html', stats=stats)


@app.route('/laporan/invoice/<int:index>')
def invoice(index):
    if 0 <= index < len(aplikasi.transaksi_list):
        transaksi = aplikasi.transaksi_list[index]
        barang = aplikasi.find_barang(aplikasi.barang_bst, transaksi.sku)
        return render_template('laporan/invoice.html', transaksi=transaksi, barang=barang, index=index)
    flash('Transaksi tidak ditemukan', 'danger')
    return redirect(url_for('transaksi_list'))


@app.route('/laporan/invoice/<int:index>/pdf')
def invoice_pdf(index):
    if 0 <= index < len(aplikasi.transaksi_list):
        transaksi = aplikasi.transaksi_list[index]
        barang = aplikasi.find_barang(aplikasi.barang_bst, transaksi.sku)
        
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        
        # Header
        p.setFont("Helvetica-Bold", 20)
        p.drawString(50, height - 50, "INVOICE")
        
        # Details
        y = height - 100
        p.setFont("Helvetica", 12)
        p.drawString(50, y, f"Konsumen: {transaksi.konsumen}")
        y -= 20
        p.drawString(50, y, f"Tanggal: {datetime.fromisoformat(transaksi.timestamp).strftime('%Y-%m-%d %H:%M:%S')}")
        y -= 30
        p.drawString(50, y, f"SKU: {barang.sku if barang else transaksi.sku}")
        y -= 20
        p.drawString(50, y, f"Nama Barang: {barang.nama if barang else 'N/A'}")
        y -= 20
        p.drawString(50, y, f"Jumlah: {transaksi.jumlah_beli}")
        y -= 20
        p.drawString(50, y, f"Harga Satuan: Rp {transaksi.subtotal / transaksi.jumlah_beli:,.0f}")
        y -= 20
        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y - 20, f"Total: Rp {transaksi.subtotal:,.0f}")
        
        p.showPage()
        p.save()
        buffer.seek(0)
        
        return send_file(buffer, mimetype='application/pdf', as_attachment=True, download_name=f'invoice_{index+1}.pdf')
    
    flash('Transaksi tidak ditemukan', 'danger')
    return redirect(url_for('transaksi_list'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

