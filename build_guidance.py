"""Menimpa bagian 'kelas' di guidance.json dengan panduan per jenis luka (DRAF untuk dr. Ridhoi).
Hanya pertolongan pertama: tanpa nama obat atau dosis. Bagian _meta/tanda_bahaya/darurat/umum dipertahankan."""
import json
from pathlib import Path

p = Path(__file__).parent / "guidance.json"
g = json.loads(p.read_text(encoding="utf-8"))

HENTI_DARAH = "Jika berdarah, tekan langsung dengan kain bersih selama 10 menit tanpa dilepas; tambah lapisan bila rembes."
BILAS = "Bilas dengan air mengalir bersih sampai kotoran terlihat hilang; jangan digosok keras."

abrasi = {
    "nama": "Luka lecet (abrasi)",
    "ringkas": "Lapisan atas kulit terkelupas akibat gesekan; biasanya perih dan merembes, tetapi dangkal.",
    "langkah": [
        "Cuci tangan dengan sabun, lalu hentikan rembesan darah dengan menekan kain bersih sebentar.",
        BILAS + " Keluarkan butiran pasir atau kotoran dengan air; jangan dikorek dengan benda tajam.",
        "Bersihkan kulit di sekitar luka dengan sabun dan air, bukan di dalam luka.",
        "Tutup dengan balutan lembap yang tidak lengket (kasa non-lengket atau plester khusus luka); lebih cepat sembuh dan tidak sakit saat diganti.",
        "Ganti balutan 1-2 kali sehari atau bila basah/kotor. Perhatikan tanda infeksi.",
    ],
    "jangan": ["Jangan mengelupas kerak atau kulit mati yang masih menempel.", "Jangan memakai pasta gigi, kopi, mentega, atau ramuan.", "Jangan dibiarkan terbuka kotor dan kering sampai berkerak tebal."],
    "rujuk": ["Kotoran atau pasir masih tertinggal dan tidak bisa dibersihkan", "Lecet luas atau sangat dalam", "Kemerahan menjalar, bengkak, nanah, atau demam", "Luka kotor dan belum ingat kapan suntik tetanus terakhir"],
    "perjalanan": "Biasanya sembuh dalam 1-2 minggu tanpa bekas dalam; sembuh dengan kulit baru merah muda.",
    "tambahan": [],
}
memar = {
    "nama": "Memar (lebam)",
    "ringkas": "Pembuluh darah kecil di bawah kulit pecah akibat benturan; kulit tidak terbuka, berubah ungu kebiruan lalu kuning-hijau.",
    "langkah": [
        "Istirahatkan bagian yang memar dan hindari beban atau gerakan yang menyakitkan.",
        "Tinggikan bagian yang memar bila memungkinkan (mis. lengan atau kaki di atas bantal).",
        "Kompres dingin yang dibungkus kain tipis, 15-20 menit, boleh diulang tiap beberapa jam pada hari pertama. Jangan tempel es langsung pada kulit.",
        "Perhatikan perubahan: bengkak yang makin tegang, nyeri yang makin berat, atau mati rasa.",
        "Untuk nyeri, tanyakan ke apoteker atau dokter pereda nyeri yang aman bagi Anda.",
    ],
    "jangan": ["Jangan memijat atau mengurut keras daerah yang memar.", "Jangan menusuk atau menyedot memar besar sendiri.", "Jangan minum obat pereda nyeri tanpa bertanya jika punya riwayat maag, ginjal, atau memakai pengencer darah."],
    "rujuk": ["Bengkak sangat tegang dengan nyeri berat, atau ujung jari/kaki dingin, pucat, mati rasa (IGD)", "Benturan di kepala disertai muntah, pusing berat, atau mengantuk berlebihan (IGD)", "Memar muncul sendiri tanpa benturan, atau mudah lebam di banyak tempat", "Nyeri tulang tajam atau tidak bisa menumpu/menggerakkan (curiga patah)", "Memar tidak membaik setelah 2 minggu"],
    "perjalanan": "Warna berubah ungu - hijau - kuning lalu hilang dalam sekitar 2 minggu.",
    "tambahan": [{"jika_fakta": ["pengencer_darah"], "pesan": "Anda memakai obat pengencer darah: lebam lebih mudah membesar. Beri tahu tenaga kesehatan hari ini, terutama bila lebam makin besar."}],
}
bakar = {
    "nama": "Luka bakar",
    "ringkas": "Kerusakan kulit akibat panas, cairan panas, api, listrik, atau bahan kimia. Dinginkan segera.",
    "langkah": [
        "Jauhkan korban dari sumber panas. Lepas cincin, gelang, jam, atau pakaian di sekitar luka sebelum bengkak, kecuali yang menempel pada kulit.",
        "Alirkan air mengalir bersuhu ruang pada luka selama sekitar 20 menit (bukan es, bukan air es). Mulailah secepatnya.",
        "Setelah didinginkan, tutup longgar dengan kain bersih atau kasa yang tidak lengket. Jangan membalut ketat.",
        "Jaga korban tetap hangat bila luka luas; hanya dinginkan area luka, bukan seluruh tubuh, terutama pada anak.",
        "Periksakan ke tenaga kesehatan bila luka lebih besar dari telapak tangan korban atau berlepuh.",
    ],
    "jangan": ["Jangan menempelkan es atau air es.", "Jangan oleskan pasta gigi, mentega, minyak, kecap, kopi, atau telur.", "Jangan memecahkan lepuh.", "Jangan melepas kain yang menempel pada luka."],
    "rujuk": ["Lebih luas dari telapak tangan korban", "Di wajah, tangan, kaki, kelamin, atau sendi", "Kulit putih, abu-abu, hitam, atau kasar dan tidak nyeri", "Akibat listrik atau bahan kimia (IGD)", "Terhirup asap atau ada suara serak/sesak (IGD)", "Korbannya bayi, anak kecil, atau lansia", "Tanda infeksi: bengkak, nanah, bau, demam"],
    "perjalanan": "Luka bakar ringan (merah, tanpa lepuh) sembuh 3-6 hari; berlepuh bisa 2-3 minggu.",
    "tambahan": [
        {"jika_fakta": ["lok_wajah_kepala", "lok_tangan_sendi", "lok_telapak_kaki", "lok_genital"], "pesan": "Lokasi luka bakar Anda termasuk area yang berisiko (wajah, tangan, kaki, sendi, kelamin): tetap periksakan ke IGD walau tampak kecil."},
        {"jika_fakta": ["gej_lepuh"], "pesan": "Lepuh melindungi kulit di bawahnya. Biarkan utuh; bila pecah sendiri, tutup dengan balutan bersih yang tidak lengket."},
    ],
}
sayat_robek = {
    "nama": "Luka sayat atau robek",
    "ringkas": "Luka terbuka akibat benda tajam atau benturan; tepinya bisa rapi atau tidak rata.",
    "langkah": [
        "Cuci tangan atau pakai sarung tangan bersih. " + HENTI_DARAH,
        "Tinggikan bagian yang terluka di atas posisi jantung bila memungkinkan.",
        "Setelah darah berhenti, " + BILAS[0].lower() + BILAS[1:],
        "Tutup dengan kasa steril atau plester luka; ganti bila basah atau kotor.",
        "Perhatikan apakah tepi luka menganga atau dalam: luka seperti itu mungkin perlu dijahit, idealnya dalam beberapa jam.",
    ],
    "jangan": ["Jangan melepas kain penekan saat darah masih rembes; tambahkan lapisan di atasnya.", "Jangan menarik benda yang tertancap; tahan dan segera ke IGD.", "Jangan menutup rapat luka yang kotor sebelum dibersihkan."],
    "rujuk": ["Tepi luka menganga atau luka dalam (mungkin perlu dijahit)", "Darah tidak berhenti setelah ditekan 10 menit (IGD)", "Luka di wajah, tangan, sendi, atau dekat mata", "Mati rasa, tidak bisa menggerakkan jari/anggota gerak", "Luka kotor dan status tetanus tidak jelas", "Tanda infeksi: kemerahan menjalar, nanah, demam"],
    "perjalanan": "Luka bersih yang dijahit sembuh dalam 1-2 minggu; tanpa jahitan 2-4 minggu.",
    "tambahan": [{"jika_fakta": ["luka_kotor"], "pesan": "Luka kotor atau berkarat: bilas lebih lama dan tanyakan suntik tetanus."}],
    "varian": {
        "sayat": {
            "nama": "Luka sayat",
            "ringkas": "Luka terbuka bertepi rapi akibat benda tajam; biasanya berdarah cukup banyak karena tepinya bersih.",
            "tambah_langkah": ["Rapatkan tepi luka dengan jari bersih saat menekan; luka sayat dalam yang tepinya bisa dirapatkan lebih baik dijahit dalam beberapa jam."],
            "tambah_rujuk": ["Luka sayat di telapak tangan, jari, atau dekat pergelangan (bisa mengenai saraf/tendon)"],
        },
        "robek": {
            "nama": "Luka robek",
            "ringkas": "Luka terbuka bertepi tidak rata akibat benturan keras atau jepitan; lebih mudah kotor dan memar di sekitarnya.",
            "tambah_langkah": ["Bilas lebih lama (beberapa menit) karena tepi tidak rata menyimpan kotoran; keluarkan kotoran yang terlihat dengan air saja."],
            "tambah_rujuk": ["Benturan keras: perhatikan nyeri tulang atau bengkak berat (curiga patah)", "Luka robek di kepala (cek tanda cedera kepala)"],
        },
    },
}
diabetik = {
    "nama": "Luka diabetes (kaki diabetik)",
    "ringkas": "Luka menahun, sering di telapak atau sela jari kaki, akibat gangguan saraf dan aliran darah; mudah infeksi dan sering tidak terasa nyeri.",
    "langkah": [
        "Hindari menapak pada luka: kurangi tekanan dengan istirahat, alas kaki lunak, atau bantalan sekeliling luka.",
        "Bilas lembut dengan air mengalir bersih atau larutan NaCl 0,9%; keringkan dengan menepuk, jangan digosok.",
        "Tutup dengan balutan bersih yang tidak lengket; ganti tiap hari atau saat basah.",
        "Periksa kedua kaki tiap hari (termasuk sela jari dan telapak; pakai cermin) dan tetap jaga kadar gula sesuai anjuran dokter.",
        "Periksakan ke dokter dalam 1-2 hari; jangan menunggu luka terasa sakit.",
    ],
    "jangan": ["Jangan memotong kapalan atau kulit mati sendiri.", "Jangan berjalan tanpa alas kaki.", "Jangan merendam kaki lama atau memakai kompres panas/botol air hangat (kulit kurang peka, mudah melepuh).", "Jangan memakai obat antiseptik keras atau ramuan."],
    "rujuk": ["Selalu perlu diperiksa dokter, idealnya dalam 1-2 hari", "Segera (IGD): kemerahan menjalar, bengkak, nanah, bau, demam, atau kulit menghitam", "Luka makin lebar atau dalam, atau tulang terlihat"],
    "perjalanan": "Penyembuhan sering berminggu-minggu sampai berbulan-bulan dan bergantung pada kontrol gula dan aliran darah.",
    "tambahan": [{"jika_fakta": ["gej_nanah_bau", "gej_demam"], "pesan": "Nanah, bau, atau demam pada luka diabetes dapat berarti infeksi berat. Segera ke IGD."}],
}
tekan = {
    "nama": "Luka tekan (dekubitus)",
    "ringkas": "Kerusakan kulit akibat tekanan lama pada area tulang menonjol (bokong, tulang ekor, pinggul, tumit) pada orang yang lama berbaring atau duduk.",
    "langkah": [
        "Bebaskan area luka dari tekanan: ubah posisi tubuh sekitar tiap 2 jam (miring sekitar 30 derajat; jangan langsung berbaring di sisi luka).",
        "Bersihkan lembut dengan air bersih atau NaCl 0,9% dan keringkan dengan menepuk; jangan menggosok atau memijat area kemerahan.",
        "Tutup dengan balutan yang tidak lengket sesuai penilaian perawat; ganti bila basah atau kotor.",
        "Jaga kulit tetap bersih dan kering (segera ganti popok/pakaian basah) dan pastikan asupan makan dan cairan cukup.",
        "Gunakan bantal/alas penyebar tekanan (kasur khusus bila ada); minta perawat menilai derajat luka.",
    ],
    "jangan": ["Jangan memijat area yang merah.", "Jangan memakai alas cincin/donat yang malah menekan di sekelilingnya.", "Jangan menarik pasien melintasi seprai (gesekan); angkat, bukan seret."],
    "rujuk": ["Selalu perlu penilaian tenaga kesehatan/perawat luka", "Luka dalam, tulang atau otot terlihat", "Nanah, bau, kemerahan menjalar, atau demam", "Luka tidak membaik dalam 1-2 minggu"],
    "perjalanan": "Tahap awal (merah yang tidak memucat) bisa membaik dalam hari bila tekanan dihilangkan; luka dalam butuh berminggu-minggu hingga berbulan-bulan.",
    "tambahan": [],
}
vena = {
    "nama": "Luka vena (borok kaki akibat gangguan aliran balik)",
    "ringkas": "Luka di tungkai bawah, sering di dekat mata kaki, pada orang dengan varises atau kaki sering bengkak; kulit sekitarnya bisa gelap dan mengeras.",
    "langkah": [
        "Tinggikan kaki di atas tinggi jantung sebisanya saat duduk atau berbaring (sekitar 30 menit, beberapa kali sehari).",
        "Bilas lembut dengan air bersih atau NaCl 0,9% dan keringkan dengan menepuk.",
        "Tutup dengan balutan penyerap cairan yang tidak lengket; ganti saat jenuh agar kulit sekitar tidak lembap lama.",
        "Jaga kulit sekitar tetap lembap (kulit kering mudah pecah) dan tetaplah aktif berjalan agar otot betis membantu aliran darah.",
        "Periksakan ke dokter; pembalut tekan baru aman dipakai setelah dokter memastikan aliran darah arteri baik.",
    ],
    "jangan": ["Jangan memasang perban/stoking tekan sendiri sebelum diperiksa dokter.", "Jangan berdiri atau duduk menggantung kaki terlalu lama.", "Jangan menggaruk atau mengorek kulit sekitar luka."],
    "rujuk": ["Perlu diperiksa dokter bila luka tidak membaik dalam 4-6 minggu", "Segera: satu kaki tiba-tiba bengkak, nyeri, hangat (curiga sumbatan vena)", "Nanah, bau, kemerahan menjalar, atau demam", "Luka sangat nyeri atau kaki dingin/pucat (curiga masalah arteri)", "Benjolan atau pertumbuhan jaringan di tepi luka"],
    "perjalanan": "Cenderung lambat (berminggu-minggu sampai berbulan-bulan) dan sering kambuh bila penyebab (varises/aliran vena) tidak ditangani.",
    "tambahan": [],
}
bukan = g["kelas"]["Bukan_luka"]

g["kelas"] = {
    "Abrasions": abrasi, "Bruises": memar, "Burns": bakar, "Cut+Laceration": sayat_robek,
    "Diabetic Wounds": diabetik, "Pressure Wounds": tekan, "Venous Wounds": vena, "Bukan_luka": bukan,
}
g["fakta_panduan"] = {
    "bekas_operasi": {
        "nama": "Luka bekas operasi",
        "ringkas": "Luka bekas operasi punya aturan perawatan dari dokter yang mengoperasi. Foto ini hanya membantu perkiraan umum.",
        "langkah": ["Ikuti petunjuk perawatan luka dari dokter/rumah sakit yang mengoperasi.", "Jaga luka bersih dan kering; jangan membuka atau melepas jahitan sendiri.", "Cuci tangan sebelum menyentuh balutan.", "Hubungi rumah sakit tempat Anda dioperasi bila ada hal yang mengkhawatirkan."],
        "rujuk": ["Nyeri meningkat, kemerahan menjalar, bengkak, nanah, atau bau", "Jahitan terbuka atau luka menganga", "Demam"],
    }
}
g["_meta"]["catatan"] = ("DRAF panduan per jenis luka, disusun dari dokumen uraian dr. Ridhoi (21 kategori + kompendium). "
                         "Hanya pertolongan pertama (tanpa dosis obat). Wajib ditinjau dan disetujui dokter; setelah disetujui ubah 'tervalidasi' menjadi true.")
g["_meta"]["tervalidasi"] = False
p.write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", list(g["kelas"]))
