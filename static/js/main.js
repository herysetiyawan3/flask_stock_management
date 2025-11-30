// Main JavaScript file

document.addEventListener('DOMContentLoaded', function() {
    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Format currency inputs
    const currencyInputs = document.querySelectorAll('input[type="number"][data-currency]');
    currencyInputs.forEach(input => {
        input.addEventListener('blur', function() {
            if (this.value) {
                const value = parseFloat(this.value);
                this.value = value.toLocaleString('id-ID');
            }
        });
    });

    // Confirm delete actions
    const deleteForms = document.querySelectorAll('form[data-confirm]');
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const message = this.getAttribute('data-confirm');
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });

    // Event delegasi: filter barang
    document.body.addEventListener('input', function (e) {
        if (e.target.classList.contains('search-barang')) {
            const input = e.target.value.toLowerCase().trim();
            const tokens = input.split(/\s+/).filter(Boolean);
            const select = e.target.closest('.item-row').querySelector('.item-select');
            Array.from(select.options).forEach(function(option, i) {
                if(i === 0) {
                    option.style.display = '';
                    return;
                }
                const text = option.textContent.toLowerCase();
                // Tampilkan jika SEMUA token ditemukan di text
                const matches = tokens.every(token => text.includes(token));
                option.style.display = matches ? '' : 'none';
            });
            select.selectedIndex = 0;
            if (select) {
                select.size = 6;
            }
        }
    });

    // Khusus: jika input search-barang blur (kehilangan fokus), dropdown select disembunyikan
    document.body.addEventListener('blur', function(e){
        if(e.target.classList && e.target.classList.contains('search-barang')){
            const select = e.target.closest('.item-row').querySelector('.item-select');
            if (select) select.size = 0;
        }
    }, true); // pakai capturing supaya event blur pasti tertangkap

    document.body.addEventListener('keydown', function(e) {
        if (e.target.classList.contains('search-barang') && e.key === 'Enter') {
            e.preventDefault();
            const row = e.target.closest('.item-row');
            const select = row.querySelector('.item-select');
            // Cari option pertama visible selain option placeholder (biasanya index 1 ke atas)
            let found = false;
            for (let i = 1; i < select.options.length; i++) {
                const opt = select.options[i];
                if (opt.style.display !== 'none') {
                    select.selectedIndex = i;
                    found = true;
                    break;
                }
            }
            if (found) {
                // Panggil updateSubtotal bila ada
                if (typeof updateSubtotal === 'function') {
                    updateSubtotal(row);
                } else {
                    // Cari dan panggil secara langsung jika fungsi di scope lain
                    const updater = window.updateSubtotal || (row && row.updateSubtotal);
                    if (typeof updater === 'function') updater(row);
                }
                // Trigger event 'change' pada select agar handler lain ikutan jalan
                const eventChange = new Event('change', { bubbles: true });
                select.dispatchEvent(eventChange);
                // Fokus ke jumlah dan kosongkan dulu isinya
                const jumlahInput = row.querySelector('.item-jumlah');
                if (jumlahInput) {
                    jumlahInput.value = '';
                    jumlahInput.focus();
                }
            }
        }
    });
});

// Sinkronisasi value select SKU|jumlah dengan input jumlah
// Agar value items[] yang terkirim sesuai input user

document.addEventListener('input', function(e) {
    if (e.target.classList.contains('item-jumlah')) {
        // Cari container baris item terdekat
        const itemRow = e.target.closest('.item-row');
        if (itemRow) {
            const jumlah = e.target.value;
            const select = itemRow.querySelector('.item-select');
            if (select && select.value) {
                const parts = select.value.split('|');
                select.value = parts[0] + '|' + jumlah;
            }
        }
    }
});


