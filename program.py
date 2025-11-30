from tabulate import tabulate

class Barang:
    def __init__(self, sku, nama, harga, stok):
        self.sku = sku
        self.nama = nama
        self.harga = harga
        self.stok = stok
        self.left = None
        self.right = None


class Transaksi:
    def __init__(self, konsumen, sku, jumlah_beli, subtotal):
        self.konsumen = konsumen
        self.sku = sku
        self.jumlah_beli = jumlah_beli
        self.subtotal = subtotal


class Aplikasi:
    def __init__(self):
        self.barang_bst = None
        self.transaksi_list = []
        self.nama_konsumen_sebelumnya = None

    def run(self):
        while True:
            print("\n<========> MENU UTAMA <========>")
            print("[1] Kelola Stok Barang")
            print("[2] Kelola Transaksi Konsumen")
            print("[0] Exit Program")
            print("<==============================>")

            menu = input("Pilih menu: ")

            if menu == "1":
                self.menu_kelola_stok_barang()
            elif menu == "2":
                self.menu_kelola_transaksi_konsumen()
            elif menu == "0":
                break
            else:
                print("Menu tidak valid. Silakan pilih lagi.")

    def menu_kelola_stok_barang(self):
        while True:
            print("\n<========> MENU KELOLA STOK BARANG <========>")
            print("[1] Input data stok barang")
            print("[2] Restok barang")
            print("[3] Tampilkan semua stok barang")
            print("[4] Cari barang dengan nomor SKU")
            print("[0] Kembali ke MENU UTAMA")
            print("<===========================================>")

            submenu = input("Pilih submenu: ")

            if submenu == "1":
                self.input_data_stok_barang()
            elif submenu == "2":
                self.restok_barang()
            elif submenu == "3":
                self.menu_lihat_data_stok_barang()
            elif submenu == "4":
                self.menu_cari_data_barang()
            elif submenu == "0":
                break
            else:
                print("Submenu tidak valid. Silakan pilih lagi.")
   
    def input_data_stok_barang(self):
        print("\n<=========> INPUT STOK BARANG <=========>")
        while True:
            sku = input("Masukkan No. SKU barang (4 digit angka) : ")
            if len(sku) == 4 and sku.isdigit():
                break
            else:
                print("No. SKU harus terdiri dari 4 digit angka")

        nama = input("Masukkan Nama Barang    : ")
        harga = float(input("Masukkan Harga Satuan   : "))
        stok = int(input("Masukkan Jumlah Stok    : "))

        if self.barang_bst is None:
            self.barang_bst = self.create_bst_node(sku, nama, harga, stok)
            print("Data stok barang berhasil diinputkan.")
        else:
            node = self.find_barang(self.barang_bst, sku)
            if node is None:
                self.insert_bst_node(self.barang_bst, sku, nama, harga, stok)
                print("Data stok barang berhasil diinputkan.")
            else:
                print("No. SKU sudah tersimpan di dalam BST. Silakan input data stok barang yang lain.")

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
        

    def restok_barang(self):
        sku = input("Masukkan No. SKU barang yang akan diupdate : ")
        node = self.find_barang(self.barang_bst, sku)

        if node is None:
            print("No. SKU yang diinputkan belum terdaftar. Silakan input data stok barang terlebih dahulu.")
        else:
            jumlah_baru = int(input("Masukkan jumlah stok baru                  : "))
            total_stok = node.stok + jumlah_baru
            node.stok = total_stok
            print("Stok barang berhasil diupdate.")

    def menu_lihat_data_stok_barang(self):
        print("\n<============> DATA SELURUH STOK BARANG <============>")
        if self.barang_bst is None:
            print("Tidak ada data stok barang.")
        else:
            headers = ["No. SKU", "Nama Barang", "Harga Satuan", "Jumlah Stok"]
            data = self.display_barang_bst(self.barang_bst)
            print(tabulate(data, headers=headers, tablefmt="pretty"))

    def display_barang_bst(self, node):
        data = []
        if node is not None:
            data.extend(self.display_barang_bst(node.left))
            data.append([node.sku, node.nama, node.harga, node.stok])
            data.extend(self.display_barang_bst(node.right))
        return data


    def menu_cari_data_barang(self):
        print("\n <===========> CARI BARANG DENGAN NO SKU <===========>")
        sku = input("Masukkan No. SKU barang yang akan dicari : ")
        node = self.find_barang(self.barang_bst, sku)

        if node is None:
            print("Barang dengan No. SKU tersebut tidak ditemukan.")
        else:
            headers = ["No. SKU", "Nama Barang", "Harga Satuan", "Jumlah Stok"]
            data = [[str(node.sku), node.nama, node.harga, node.stok]]
            print(tabulate(data, headers=headers, tablefmt="pretty"))

    def menu_kelola_transaksi_konsumen(self):
        while True:
            print("\n<=======> MENU KELOLA TRANSAKSI KONSUMEN <=======>")
            print("[1] Input Data Transaksi Baru")
            print("[2] Lihat Data Seluruh Transaksi Konsumen")
            print("[3] Lihat Data Transaksi Berdasarkan Subtotal")
            print("[4] Lihat Data Transaksi Berdasarkan Nama Konsumen")
            print("[0] Kembali ke MENU UTAMA")
            print("<================================================>")

            submenu = input("Pilih submenu : ")

            if submenu == "1":
                self.input_data_transaksi_baru()
            elif submenu == "2":
                self.lihat_data_seluruh_transaksi_konsumen()
            elif submenu == "3":
                self.lihat_data_transaksi_berdasarkan_subtotal()
            elif submenu == "4":
                self.lihat_data_transaksi_berdasarkan_nama()
            elif submenu == "0":
                break
            else:
                print("Sub menu tidak valid. Silakan pilih lagi.")

    def input_data_transaksi_baru(self):
        while True:
            print("\n<======== ======> INPUT DATA TRANSAKSI <====>")
            konsumen = input("Masukkan Nama Konsumen: ")
            sku = input("Masukkan No. SKU barang yang dibeli: ")
            jumlah_beli = int(input("Masukkan Jumlah Beli: "))
            print("<=========================================>")

            node = self.find_barang(self.barang_bst, sku)

            if node is None:
                print("No. SKU yang diinputkan belum terdaftar.")
            else:
                harga = node.harga
                subtotal = harga * jumlah_beli

                if node.stok >= jumlah_beli:
                    node.stok -= jumlah_beli
                    self.transaksi_list.append(Transaksi(konsumen, sku, jumlah_beli, subtotal))
                    print("Data Transaksi Konsumen berhasil diinputkan.")
                else:
                    print("Jumlah Stok No. SKU yang Anda beli tidak mencukupi.")

            lanjut = input("Apakah ingin memasukkan transaksi lainnya? (Y/N): ")
            if lanjut.lower() != "y":
                break


    def lihat_data_seluruh_transaksi_konsumen(self):
        print("\n <==================> DATA SELURUH TRANSAKSI KONSUMEN <==================>")
        if len(self.transaksi_list) > 0:
            headers = ["No. Transaksi", "Nama Konsumen", "No. SKU barang", "Jumlah beli", "Subtotal"]
            data = []
            for i, transaksi in enumerate(self.transaksi_list, start=1):
                nama_konsumen = transaksi.konsumen
                sku_barang = transaksi.sku
                jumlah_beli = transaksi.jumlah_beli
                subtotal = transaksi.subtotal
                data.append([i, nama_konsumen, sku_barang, jumlah_beli, subtotal])
            print(tabulate(data, headers=headers, tablefmt="pretty"))
        else:
            print("Tidak ada data transaksi konsumen.")

    def lihat_data_transaksi_berdasarkan_nama(self):
        print("\n<========> DATA TRANSAKSI BERDASARKAN NAMA KONSUMEN <========>")
        nama_konsumen = input("Masukkan Nama Konsumen : ")
        filtered_transaksis = [transaksi for transaksi in self.transaksi_list if transaksi.konsumen.lower() == nama_konsumen.lower()]

        if len(filtered_transaksis) > 0:
            headers = ["No. Transaksi", "No. SKU barang", "Jumlah beli", "Subtotal"]
            data = []
            for i, transaksi in enumerate(filtered_transaksis, start=1):
                data.append([i, transaksi.sku, transaksi.jumlah_beli, transaksi.subtotal])
            print(tabulate(data, headers=headers, tablefmt="pretty"))
        else:
            print(f"Tidak ada data transaksi konsumen dengan nama '{nama_konsumen}'.")

    def lihat_data_transaksi_berdasarkan_subtotal(self):
        print("\n<========> DATA TRANSAKSI BERDASARKAN SUBTOTAL <========>")  
        if len(self.transaksi_list) > 0:
            sorted_list = sorted(self.transaksi_list, key=lambda x: x.subtotal, reverse=True)
            headers = ["No.", "Nama Konsumen", "No. SKU barang", "Jumlah Beli", "Subtotal"]
            data = []
            for i, transaksi in enumerate(sorted_list, start=1):
                data.append([i, transaksi.konsumen, transaksi.sku, transaksi.jumlah_beli, transaksi.subtotal])
            print(tabulate(data, headers=headers, tablefmt="pretty"))
        else:
            print("Tidak ada data transaksi konsumen.")

    def run(self):
        while True:
            print("\n<========> MENU UTAMA <========>")
            print("[1] Kelola Stok Barang")
            print("[2] Kelola Transaksi Konsumen")
            print("[0] Exit Program")
            print("<==============================>")

            menu = input("Pilih menu : ")

            if menu == "1":
                self.menu_kelola_stok_barang()
            elif menu == "2":
                self.menu_kelola_transaksi_konsumen()
            elif menu == "0":
                print("Terima kasih telah menggunakan program.")
                break
            else:
                print("Menu tidak valid. Silakan pilih lagi.")

# Menjalankan program
program = Aplikasi()
program.run()