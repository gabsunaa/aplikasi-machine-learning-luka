"""Membuat kronologi_rules.json dan bobot_kronologi_untuk_dokter.csv.

Semua bobot di sini adalah DRAF yang disusun dari dokumen uraian dr. Ridhoi (bukan hasil pelatihan).
Ubah angka di berkas ini (atau langsung di JSON), lalu jalankan:  python build_rules.py
"""
import csv
import json
from pathlib import Path

A, B, U, C, D, P, V = ("Abrasions", "Bruises", "Burns", "Cut+Laceration", "Diabetic Wounds",
                       "Pressure Wounds", "Venous Wounds")
KRONIS = (D, P, V)
AKUT = (A, B, U, C)


def f(label, kata, bukti):
    return {"label": label, "kata_kunci": kata, "bukti": bukti}


def akut_turun(nilai=0.3):
    return {k: nilai for k in AKUT}


# ----------------------------------------------------------------- LUKA
luka_fakta = {
    # mekanisme
    "mek_gesek": f("Terjatuh / tergores / terseret permukaan kasar",
                   ["jatuh", "terjatuh", "*gesek*", "tergores", "terseret", "lecet", "kesrempet", "terpeleset", "*seret*", "kulit terkelupas"],
                   {A: 4, C: 1.5, B: 1.5, U: 0.3, **{k: 0.5 for k in KRONIS}}),
    "mek_tajam": f("Terkena benda tajam (pisau, pecahan kaca, gunting, silet)",
                   ["pisau", "silet", "gunting", "pecahan kaca", "beling", "*sayat*", "terpotong", "teriris", "cutter", "parang", "golok", "kaca pecah"],
                   {C: 4, A: 0.8, B: 0.3, U: 0.2, **{k: 0.4 for k in KRONIS}}),
    "mek_tumpul": f("Terbentur / terjepit / dipukul benda tumpul",
                    ["terbentur", "benturan", "dipukul", "terjepit", "tertimpa", "kejedot", "kepentok", "terhantam", "ditabrak", "jepit pintu"],
                    {B: 4, C: 2, A: 1, U: 0.2, **{k: 0.4 for k in KRONIS}}),
    "mek_panas": f("Terkena panas (air panas, api, minyak panas, knalpot, setrika)",
                   ["air panas", "*siram*", "minyak panas", "api", "terbakar", "kompor", "knalpot", "setrika", "uap panas", "air mendidih", "melepuh karena panas", "kena panas"],
                   {U: 6, **{k: 0.3 for k in (A, B, C)}, **{k: 0.3 for k in KRONIS}}),
    "mek_kimia_listrik": f("Terkena bahan kimia atau listrik",
                           ["bahan kimia", "*asam keras*", "air keras", "soda api", "pemutih", "tersengat listrik", "kesetrum", "strum listrik", "arus listrik"],
                           {U: 5, **{k: 0.3 for k in (A, B, C)}}),
    "mek_perlahan": f("Muncul perlahan, tanpa kecelakaan yang jelas",
                      ["muncul sendiri", "tiba tiba ada luka", "lama kelamaan", "perlahan", "tidak tahu penyebab", "tak tahu penyebab", "tanpa sebab", "tidak sembuh sembuh", "borok"],
                      {D: 2, P: 2, V: 2.5, **{k: 0.3 for k in AKUT}}),
    "mek_gigitan_hewan": f("Gigitan atau cakaran hewan",
                           ["digigit anjing", "digigit kucing", "gigitan anjing", "gigitan kucing", "cakaran kucing", "dicakar", "digigit monyet", "gigitan hewan", "digigit tikus"],
                           {C: 2, A: 1}),
    "bekas_operasi": f("Luka bekas operasi atau jahitan",
                       ["bekas operasi", "luka operasi", "bekas jahitan", "jahitan terbuka", "habis operasi", "pasca operasi", "sesudah operasi"],
                       {}),
    "luka_kotor": f("Luka kotor (tanah, karat, kotoran) atau tertusuk benda berkarat",
                    ["tanah", "berkarat", "karat", "paku", "kotor", "lumpur", "got", "tertusuk"],
                    {}),
    # kondisi penyerta
    "diabetes": f("Punya diabetes (kencing manis / gula darah tinggi)",
                  ["diabetes", "kencing manis", "gula darah tinggi", "dm tipe", "penderita dm", "kadar gula tinggi", "sakit gula"],
                  {D: 5, V: 1.5, P: 1.5, **{k: 0.7 for k in (A, B, U)}}),
    "tirah_baring": f("Berbaring lama / lumpuh / duduk kursi roda",
                      ["tirah baring", "berbaring lama", "lumpuh", "kursi roda", "bedrest", "stroke", "tidak bisa bergerak", "terbaring", "sakit lama di tempat tidur", "dirawat lama"],
                      {P: 6, D: 1.2, **{k: 0.4 for k in (A, B, C, U)}}),
    "varises": f("Varises, kaki bengkak menahun, atau sering berdiri lama",
                 ["varises", "kaki bengkak", "pembuluh balik", "berdiri lama", "bengkak kaki", "insufisiensi vena"],
                 {V: 5, **{k: 0.6 for k in (A, B, C, U)}}),
    "pengencer_darah": f("Minum obat pengencer darah",
                         ["pengencer darah", "warfarin", "aspirin", "clopidogrel", "obat jantung pengencer", "obat pengencer"],
                         {B: 3}),
    # lokasi
    "lok_telapak_kaki": f("Di telapak kaki / sela jari kaki",
                          ["telapak kaki", "sela jari kaki", "jari kaki", "ujung kaki", "tumit", "bagian bawah kaki"],
                          {D: 4, P: 1.5, **{k: 0.8 for k in (A, B, C)}}),
    "lok_mata_kaki": f("Di mata kaki / betis bagian bawah",
                       ["mata kaki", "pergelangan kaki", "betis bawah", "sekitar mata kaki", "tulang kering bawah"],
                       {V: 3.5, D: 1.5}),
    "lok_tonjolan_tulang": f("Di bokong, tulang ekor, pinggul, atau tumit (area tertekan)",
                             ["bokong", "tulang ekor", "pantat", "pinggul", "punggung bawah", "sakrum", "tulang belakang", "area tertekan"],
                             {P: 5, **{k: 0.6 for k in (A, B, C, U)}}),
    "lok_wajah_kepala": f("Di wajah atau kepala",
                          ["wajah", "muka", "kepala", "dahi", "pipi", "kelopak mata", "bibir", "hidung"],
                          {}),
    "lok_tangan_sendi": f("Di tangan, jari, atau dekat sendi",
                          ["tangan", "jari tangan", "telapak tangan", "sendi", "siku", "lutut", "pergelangan tangan"],
                          {}),
    "lok_genital": f("Di area kelamin atau selangkangan",
                     ["kelamin", "alat kelamin", "selangkangan", "genital", "anus"],
                     {}),
    # gejala
    "gej_lepuh": f("Ada lepuh berisi cairan",
                   ["lepuh", "melepuh", "bula", "gelembung berisi air", "gelembung air"],
                   {U: 4, **{k: 0.6 for k in (A, C)}}),
    "gej_tidak_nyeri": f("Luka tidak terasa nyeri / mati rasa",
                         ["tidak terasa nyeri", "tidak nyeri", "tidak sakit", "mati rasa", "kebas", "baal", "tidak terasa sakit", "kesemutan"],
                         {D: 3, P: 1.5, U: 1.2}),
    "gej_nyeri_hebat": f("Nyeri sangat hebat",
                         ["nyeri hebat", "sangat nyeri", "sakit sekali", "sakit banget", "nyeri sekali", "nyerinya parah", "nyeri berat"],
                         {}),
    "gej_nanah_bau": f("Keluar nanah atau berbau tidak sedap",
                       ["nanah", "berbau", "bau busuk", "bau tidak sedap", "bernanah", "cairan kuning kehijauan", "cairan kuning"],
                       {D: 1.5, P: 1.5, V: 1.5}),
    "gej_demam": f("Demam atau menggigil",
                   ["demam", "panas badan", "meriang", "menggigil", "badan panas", "suhu tinggi"],
                   {}),
    "gej_bengkak_biru": f("Bengkak dan lebam kebiruan",
                          ["bengkak", "lebam", "memar", "biru", "kebiruan", "kebiru biruan", "ungu"],
                          {B: 5, **{k: 0.7 for k in (A, U)}}),
    "gej_kulit_menghitam": f("Kulit sekitar luka menghitam, mengeras, atau cokelat keabuan",
                             ["menghitam", "kulit gelap", "kulit mengeras", "kecokelatan", "cokelat keabuan", "hiperpigmentasi", "bekas kehitaman"],
                             {V: 3, D: 1.5}),
    "gej_tulang_terlihat": f("Luka sangat dalam sampai tulang, otot, atau tendon terlihat",
                             ["tulang terlihat", "tulang kelihatan", "otot terlihat", "tendon terlihat", "luka dalam sekali", "dagingnya terlihat", "daging terlihat", "luka menganga lebar"],
                             {}),
    # lama
    "lama_baru": f("Baru terjadi (hari ini / kemarin)",
                   ["baru saja", "barusan", "tadi", "hari ini", "kemarin", "semalam", "tadi pagi", "tadi malam", "beberapa jam"],
                   {**{k: 1.5 for k in AKUT}, **{k: 0.5 for k in KRONIS}}),
    "lama_hari": f("Beberapa hari",
                   ["beberapa hari", "tiga hari", "empat hari", "lima hari", "seminggu", "satu minggu", "*hari yang lalu*"],
                   {}),
    "lama_minggu": f("Lebih dari 2 minggu",
                     ["dua minggu", "tiga minggu", "2 minggu", "3 minggu", "berminggu minggu", "sudah lama", "lebih dari 2 minggu"],
                     {D: 2, P: 2, V: 2, **{k: 0.6 for k in AKUT}}),
    "lama_bulan": f("Lebih dari 1 bulan / tidak sembuh-sembuh",
                    ["sebulan", "satu bulan", "berbulan bulan", "dua bulan", "3 bulan", "tidak kunjung sembuh", "tidak sembuh sembuh", "bertahun tahun", "menahun", "kronis"],
                    {D: 3, P: 3, V: 3, **akut_turun(0.25)}),
}

luka_kelompok = [
    {"id": "mekanisme", "judul": "Bagaimana kejadiannya?", "tipe": "multi",
     "fakta": ["mek_gesek", "mek_tajam", "mek_tumpul", "mek_panas", "mek_kimia_listrik", "mek_perlahan", "mek_gigitan_hewan", "bekas_operasi", "luka_kotor"]},
    {"id": "lokasi", "judul": "Di bagian tubuh mana?", "tipe": "multi",
     "fakta": ["lok_telapak_kaki", "lok_mata_kaki", "lok_tonjolan_tulang", "lok_wajah_kepala", "lok_tangan_sendi", "lok_genital"]},
    {"id": "gejala", "judul": "Kondisi lukanya", "tipe": "multi",
     "fakta": ["gej_lepuh", "gej_tidak_nyeri", "gej_nyeri_hebat", "gej_nanah_bau", "gej_demam", "gej_bengkak_biru", "gej_kulit_menghitam"]},
    {"id": "penyerta", "judul": "Kondisi penyerta", "tipe": "multi",
     "fakta": ["diabetes", "tirah_baring", "varises", "pengencer_darah"]},
    {"id": "lama", "judul": "Sudah berapa lama?", "tipe": "single",
     "fakta": ["lama_baru", "lama_hari", "lama_minggu", "lama_bulan"]},
]

luka_peringatan = [
    {"id": "p_diabetes", "jika_semua": ["diabetes"], "pesan": "Luka pada penderita diabetes mudah terinfeksi dan lambat sembuh. Sebaiknya diperiksakan ke dokter dalam 1-2 hari, jangan menunggu.", "tingkat": "rujuk"},
    {"id": "p_pengencer", "jika_semua": ["pengencer_darah"], "pesan": "Obat pengencer darah membuat perdarahan dan lebam lebih sulit berhenti. Beri tahu tenaga kesehatan bahwa Anda memakainya.", "tingkat": "rujuk"},
    {"id": "p_kotor", "jika_semua": ["luka_kotor"], "pesan": "Luka kotor atau tertusuk benda berkarat berisiko tetanus. Tanyakan ke tenaga kesehatan apakah perlu suntik tetanus.", "tingkat": "rujuk"},
    {"id": "p_gigitan", "jika_semua": ["mek_gigitan_hewan"], "pesan": "Gigitan atau cakaran hewan: cuci dengan sabun dan air mengalir sekitar 15 menit, lalu segera ke fasilitas kesehatan (risiko rabies, tetanus, dan infeksi).", "tingkat": "rujuk"},
    {"id": "p_bakar_area", "jika_semua": ["mek_panas"], "jika_salah_satu": ["lok_wajah_kepala", "lok_tangan_sendi", "lok_telapak_kaki", "lok_genital"], "pesan": "Luka bakar di wajah, tangan, kaki, sendi, atau kelamin perlu dinilai di IGD meski kecil.", "tingkat": "rujuk"},
    {"id": "p_lepuh_bakar", "jika_semua": ["gej_lepuh", "mek_panas"], "pesan": "Jangan memecahkan lepuh. Lepuh yang luas sebaiknya dinilai tenaga kesehatan.", "tingkat": "rujuk"},
    {"id": "p_infeksi", "jika_semua": ["gej_nanah_bau"], "pesan": "Nanah atau bau menandakan kemungkinan infeksi. Periksakan ke tenaga kesehatan secepatnya.", "tingkat": "rujuk"},
    {"id": "p_demam", "jika_semua": ["gej_demam"], "pesan": "Demam bersama luka dapat berarti infeksi. Periksakan ke tenaga kesehatan hari ini.", "tingkat": "rujuk"},
    {"id": "p_nyeri_hebat", "jika_semua": ["gej_nyeri_hebat"], "pesan": "Nyeri yang sangat hebat tidak sebanding dengan luka kecil dan bisa berarti cedera lebih dalam. Segera periksa.", "tingkat": "rujuk"},
    {"id": "p_tak_nyeri_bakar", "jika_semua": ["gej_tidak_nyeri", "mek_panas"], "pesan": "Luka bakar yang tidak terasa nyeri bisa berarti lapisan kulit yang dalam. Segera ke IGD.", "tingkat": "rujuk"},
    {"id": "p_wajah", "jika_semua": ["lok_wajah_kepala"], "jika_salah_satu": ["mek_tajam", "mek_tumpul"], "pesan": "Luka di wajah atau kepala sebaiknya dinilai tenaga kesehatan (risiko jahitan, cedera kepala, dan bekas luka).", "tingkat": "rujuk"},
    {"id": "p_kelamin", "jika_semua": ["lok_genital"], "pesan": "Luka di area kelamin sebaiknya dinilai tenaga kesehatan.", "tingkat": "rujuk"},
    {"id": "p_kronis", "jika_semua": ["lama_bulan"], "pesan": "Luka yang lebih dari 1 bulan tidak sembuh perlu diperiksa dokter (penyebab dasarnya perlu dicari).", "tingkat": "rujuk"},
    {"id": "p_operasi", "jika_semua": ["bekas_operasi"], "pesan": "Luka bekas operasi: hubungi dokter atau rumah sakit yang mengoperasi bila ada nyeri meningkat, kemerahan, nanah, atau jahitan terbuka.", "tingkat": "rujuk"},
]

luka_darurat = [
    {"id": "d_tulang", "kata_kunci": ["tulang terlihat", "tulang kelihatan", "usus keluar", "isi perut keluar", "tertusuk dada", "tertusuk perut", "otot terlihat"],
     "pesan": "Kronologi menyebut luka yang sangat dalam atau mengenai dada/perut."},
    {"id": "d_amputasi", "kata_kunci": ["jari putus", "tangan putus", "kaki putus", "terpotong putus", "amputasi", "tergilas"],
     "pesan": "Kronologi menyebut bagian tubuh putus atau tergilas."},
    {"id": "d_kepala", "semua": [["kepala", "benturan kepala", "kepala terbentur", "kepala membentur", "terbentur kepala", "kepala kejedot", "kepala kepentok"],
                                 ["muntah", "pingsan", "bingung", "kejang", "tidak sadar", "mengantuk berat", "lemas", "darah dari telinga", "darah dari hidung"]],
     "pesan": "Benturan kepala disertai muntah, pingsan, bingung, atau kejang bisa berarti cedera kepala berat."},
    {"id": "d_lehernya", "semua": [["leher", "tulang belakang", "punggung"], ["lumpuh", "tidak bisa menggerakkan", "mati rasa", "kebas", "tidak bisa gerak"]],
     "pesan": "Nyeri leher/punggung disertai lemah atau mati rasa bisa berarti cedera tulang belakang. Jangan digerakkan."},
]

luka_darurat_fakta = [
    {"id": "df_listrik_kimia", "fakta": ["mek_kimia_listrik"], "pesan": "Luka akibat listrik atau bahan kimia perlu penilaian segera di IGD, meski tampak kecil."},
    {"id": "df_tulang", "fakta": ["gej_tulang_terlihat"], "pesan": "Luka yang dalam sampai tulang, otot, atau tendon terlihat perlu penanganan segera di IGD."},
]

# ----------------------------------------------------------------- RUAM
R = {"DER": "Dermatitis (eksim/kontak)", "FOL": "Folliculitis", "HZ": "Herpes Zoster", "IMP": "Impetigo",
     "INS": "Insect Bite", "PPE": "Pigmented purpuric eruption", "PSO": "Psoriasis", "TIN": "Tinea", "URT": "Urticaria"}
DER, FOL, HZ, IMP, INS, PPE, PSO, TIN, URT = (R[k] for k in ("DER", "FOL", "HZ", "IMP", "INS", "PPE", "PSO", "TIN", "URT"))

ruam_fakta = {
    "gatal_hebat": f("Gatal sekali", ["gatal sekali", "sangat gatal", "gatal banget", "gatal hebat", "gatal parah", "gatal terus"], {DER: 2, URT: 2, INS: 1.5, TIN: 1.3, HZ: 0.5, PPE: 0.5}),
    "gatal_malam": f("Gatal makin parah malam hari", ["gatal malam", "gatal di malam", "malam hari gatal", "terutama malam"], {DER: 2.5, PSO: 0.7}),
    "nyeri_terbakar": f("Nyeri / terasa terbakar / perih sebelum atau saat ruam", ["rasa terbakar", "terasa terbakar", "nyeri menyetrum", "nyeri seperti terbakar", "perih", "nyeri saraf", "nyeri tertusuk"], {HZ: 3, URT: 0.7, TIN: 0.6}),
    "kering_sisik": f("Kulit kering, bersisik tebal keperakan", ["bersisik", "*sisik*", "kering mengelupas", "sisik putih", "sisik keperakan", "kulit kering"], {PSO: 3, DER: 1.5, TIN: 2}),
    "bentol_pindah": f("Bentol-bentol timbul tenggelam / berpindah tempat", ["bentol", "biduran", "berpindah", "hilang timbul", "hilang dalam sehari", "hilang dalam beberapa jam", "bentol pindah"], {URT: 6, INS: 1.5, DER: 0.8}),
    "lepuh_cairan": f("Lenting / lepuh berisi cairan", ["lenting", "lepuh", "melepuh", "gelembung kecil", "gelembung berisi air", "vesikel"], {HZ: 3, IMP: 2, DER: 1.3, URT: 0.3, PPE: 0.3}),
    "krusta_madu": f("Koreng kuning seperti madu", ["koreng", "kuning madu", "madu", "keropeng kuning", "keropeng", "krusta"], {IMP: 6, FOL: 1.5}),
    "bintik_coklat": f("Bintik cokelat kemerahan seperti paprika, tidak gatal", ["bintik cokelat", "bintik coklat", "bintik merah kecoklatan", "bintik seperti paprika", "bintik kemerahan kecil", "tidak memucat"], {PPE: 6, URT: 0.4}),
    "bintil_rambut": f("Bintil di pangkal rambut / berisi nanah kecil", ["bintil", "jerawat di badan", "bisul kecil", "pangkal rambut", "bintik bernanah", "nanah kecil"], {FOL: 5, IMP: 1.3, INS: 0.8}),
    # pola
    "pola_cincin": f("Bentuk cincin / bulat dengan tepi aktif dan tengah lebih jernih", ["cincin", "bulat", "melingkar", "tepi merah", "tepi meninggi", "tepi aktif", "kurap", "panu"], {TIN: 6, DER: 1.2}),
    "satu_sisi": f("Hanya di satu sisi tubuh, mengikuti garis saraf", ["satu sisi", "sebelah kanan saja", "sebelah kiri saja", "sepihak", "satu sisi badan", "mengikuti saraf", "garis saraf", "setengah badan"], {HZ: 7, TIN: 0.7, URT: 0.2}),
    "lipatan": f("Di lipatan kulit (siku dalam, belakang lutut, leher)", ["lipatan", "belakang lutut", "lipatan siku", "siku bagian dalam", "leher", "ketiak"], {DER: 3, TIN: 1.3, PSO: 0.8}),
    "siku_lutut": f("Di siku, lutut, kulit kepala, atau punggung bawah", ["siku", "lutut", "kulit kepala", "punggung bawah", "pusar", "bagian luar siku"], {PSO: 6, DER: 0.8}),
    "area_kontak": f("Di area yang kontak dengan sesuatu (jam tangan, perhiasan, sabun, sarung tangan)", ["jam tangan", "perhiasan", "cincin logam", "kalung", "sarung tangan", "karet", "kancing", "ikat pinggang", "tempat menempel"], {DER: 5}),
    "tungkai_bawah": f("Di tungkai bawah (betis, kaki)", ["tungkai bawah", "betis", "tulang kering", "punggung kaki", "dua kaki", "kaki bagian bawah"], {PPE: 4, INS: 1.3}),
    # pemicu
    "produk_baru": f("Memakai sabun / kosmetik / deterjen / produk baru", ["sabun baru", "produk baru", "kosmetik baru", "deterjen baru", "skincare baru", "pelembap baru", "pewangi", "cat rambut", "pewarna", "parfum baru"], {DER: 5}),
    "serangga": f("Digigit serangga (nyamuk, kutu busuk, tungau, semut)", ["gigitan nyamuk", "digigit nyamuk", "gigitan serangga", "digigit serangga", "kutu busuk", "tungau", "digigit semut", "gigitan semut", "tawon", "lebah", "ulat bulu", "digigit kutu"], {INS: 6, URT: 1.3}),
    "cukur_kolam": f("Habis bercukur, waxing, atau berendam di kolam / jacuzzi", ["bercukur", "cukur", "waxing", "kolam renang", "jacuzzi", "berendam", "mencabut bulu"], {FOL: 4, DER: 1.2}),
    "atopi": f("Riwayat eksim / alergi / asma / rinitis (diri atau keluarga)", ["riwayat eksim", "riwayat alergi", "asma", "rinitis alergi", "alergi debu", "dermatitis atopik", "keluarga eksim", "bersin bersin"], {DER: 3, URT: 1.3}),
    "obat_baru": f("Baru memakai obat atau suplemen baru", ["obat baru", "baru minum obat", "baru makan obat", "antibiotik", "suplemen baru", "baru mulai obat", "habis minum obat", "setelah minum obat"], {URT: 2, PPE: 1.5}),
    "hewan": f("Kontak dengan hewan (kucing, anjing, sapi) atau tanah", ["kucing", "anjing", "hewan peliharaan", "sapi", "berkebun", "tanah", "kontak hewan", "kelinci"], {TIN: 2.5, INS: 1.3}),
    "menular": f("Sekitar ada yang tertular / sering berbagi handuk, baju, atau kamar", ["menular", "tertular", "teman sekolah", "adik juga", "keluarga juga", "satu rumah juga", "berbagi handuk", "pinjam handuk", "anak sekolah"], {IMP: 3, TIN: 1.8, INS: 1.3}),
    "imun_usia": f("Usia lanjut, stres berat, atau daya tahan tubuh menurun", ["lansia", "usia lanjut", "stres berat", "daya tahan tubuh menurun", "hiv", "kemoterapi", "imunosupresan", "kurang tidur lama", "kelelahan berat"], {HZ: 2, PSO: 1.3}),
    "gej_demam_r": f("Demam", ["demam", "panas badan", "meriang", "menggigil"], {}),
    "dekat_mata": f("Di dekat mata, dahi, atau ujung hidung", ["dekat mata", "sekitar mata", "dahi", "ujung hidung", "kelopak mata", "pelipis"], {HZ: 1.5}),
    "menyebar_cepat": f("Menyebar cepat dalam hitungan jam", ["menyebar cepat", "cepat menyebar", "makin meluas", "dalam hitungan jam", "cepat sekali meluas", "bertambah banyak cepat"], {}),
    "lama_baru_r": f("Baru muncul (hari ini / kemarin)", ["baru muncul", "baru saja", "hari ini", "kemarin", "semalam", "tadi pagi", "tadi malam", "beberapa jam"], {URT: 2, INS: 1.5, HZ: 1.3, PSO: 0.5}),
    "lama_hari_r": f("Beberapa hari", ["beberapa hari", "tiga hari", "empat hari", "lima hari", "seminggu", "satu minggu"], {HZ: 1.2, IMP: 1.2}),
    "lama_minggu_r": f("Lebih dari 2 minggu", ["dua minggu", "tiga minggu", "2 minggu", "3 minggu", "berminggu minggu", "sudah lama", "sebulan"], {PSO: 2, TIN: 2, DER: 1.5, URT: 0.5, HZ: 0.5}),
    "lama_bulan_r": f("Lebih dari 3 bulan / hilang timbul menahun", ["berbulan bulan", "bertahun tahun", "menahun", "hilang timbul", "kambuh kambuhan", "kambuhan", "kronis", "3 bulan"], {PSO: 3, DER: 3, TIN: 1.5, PPE: 2, URT: 0.4, HZ: 0.2, IMP: 0.3, INS: 0.2}),
}

ruam_kelompok = [
    {"id": "pola", "judul": "Seperti apa ruamnya?", "tipe": "multi",
     "fakta": ["gatal_hebat", "gatal_malam", "nyeri_terbakar", "kering_sisik", "bentol_pindah", "lepuh_cairan", "krusta_madu", "bintik_coklat", "bintil_rambut"]},
    {"id": "lokasi", "judul": "Letak dan bentuk", "tipe": "multi",
     "fakta": ["pola_cincin", "satu_sisi", "lipatan", "siku_lutut", "area_kontak", "tungkai_bawah", "dekat_mata"]},
    {"id": "pemicu", "judul": "Kemungkinan pemicu", "tipe": "multi",
     "fakta": ["produk_baru", "serangga", "cukur_kolam", "atopi", "obat_baru", "hewan", "menular", "imun_usia"]},
    {"id": "penyerta", "judul": "Gejala lain", "tipe": "multi", "fakta": ["gej_demam_r", "menyebar_cepat"]},
    {"id": "lama", "judul": "Sudah berapa lama?", "tipe": "single",
     "fakta": ["lama_baru_r", "lama_hari_r", "lama_minggu_r", "lama_bulan_r"]},
]

ruam_peringatan = [
    {"id": "r_obat", "jika_semua": ["obat_baru"], "pesan": "Ruam setelah obat baru: tanyakan ke dokter atau apoteker apakah obat itu perlu diganti. Jangan menghentikan obat penting (mis. obat jantung, kejang, atau diabetes) tanpa bertanya lebih dulu.", "tingkat": "rujuk"},
    {"id": "r_mata", "jika_semua": ["dekat_mata"], "pesan": "Ruam di sekitar mata, dahi, atau ujung hidung perlu dinilai dokter segera karena bisa mengenai mata.", "tingkat": "rujuk"},
    {"id": "r_demam_sebar", "jika_semua": ["gej_demam_r", "menyebar_cepat"], "pesan": "Demam dengan ruam yang cepat menyebar perlu diperiksa hari ini juga.", "tingkat": "rujuk"},
    {"id": "r_hz", "jika_semua": ["satu_sisi", "nyeri_terbakar"], "pesan": "Ruam satu sisi yang nyeri-terbakar mengarah ke herpes zoster. Pengobatan paling efektif bila dimulai dalam 3 hari sejak ruam muncul.", "tingkat": "rujuk"},
    {"id": "r_imun", "jika_semua": ["imun_usia", "lepuh_cairan"], "pesan": "Lepuh pada orang dengan daya tahan tubuh menurun atau usia lanjut perlu diperiksa dokter segera.", "tingkat": "rujuk"},
    {"id": "r_menular", "jika_semua": ["menular", "krusta_madu"], "pesan": "Koreng yang menular: pisahkan handuk dan pakaian, cuci tangan, dan periksa ke dokter.", "tingkat": "rujuk"},
]

ruam_darurat = [
    {"id": "rd_lepuh_obat", "semua": [["kulit mengelupas", "kulit melepuh luas", "kulit terkelupas", "lepuh di mulut", "luka di mulut", "mata merah dan nyeri", "luka di kelamin", "kulit lepas"],
                                       ["obat", "demam", "antibiotik", "baru minum"]],
     "pesan": "Kulit mengelupas atau melepuh luas bersama obat/demam bisa berarti reaksi obat berat (SJS/TEN)."},
    {"id": "rd_leher_kaku", "kata_kunci": ["leher kaku", "kaku kuduk", "tidak bisa menekuk leher"],
     "pesan": "Leher kaku disertai ruam dan demam bisa berarti infeksi berat."},
    {"id": "rd_petekie_demam", "semua": [["tidak memucat", "bintik ungu", "bintik merah ungu", "bintik hitam"], ["demam", "panas", "lemas sekali", "tidak sadar"]],
     "pesan": "Bintik ungu yang tidak memucat disertai demam perlu penanganan segera."},
]

DARURAT_GLOBAL = [
    {"id": "g_napas", "kata_kunci": ["sesak", "sulit bernapas", "sulit napas", "susah napas", "napas berat", "mengi", "tidak bisa bernapas", "napas pendek", "tercekik"],
     "pesan": "Kronologi menyebut sesak atau sulit bernapas."},
    {"id": "g_bengkak_saluran", "kata_kunci": ["bibir bengkak", "lidah bengkak", "tenggorokan bengkak", "tenggorokan terasa menutup", "suara serak mendadak", "bengkak di wajah", "kelopak mata bengkak", "bibir membengkak", "lidah membengkak"],
     "pesan": "Pembengkakan bibir, lidah, atau tenggorokan bisa menutup jalan napas (alergi berat)."},
    {"id": "g_kesadaran", "kata_kunci": ["pingsan", "tidak sadar", "tak sadarkan diri", "kejang", "tidak responsif", "tidak bangun", "kesadaran menurun"],
     "pesan": "Kronologi menyebut pingsan, kejang, atau penurunan kesadaran."},
    {"id": "g_darah", "kata_kunci": ["darah tidak berhenti", "darah tak berhenti", "pendarahan hebat", "perdarahan hebat", "darah mengucur", "darah menyembur", "darah deras", "darah terus keluar", "darah muncrat"],
     "pesan": "Kronologi menyebut perdarahan yang tidak berhenti."},
    {"id": "g_ular", "kata_kunci": ["digigit ular", "gigitan ular", "dipatuk ular", "patukan ular"],
     "pesan": "Gigitan ular perlu penanganan segera di IGD."},
    {"id": "g_asap", "kata_kunci": ["terhirup asap", "menghirup asap", "keracunan gas", "terhirup gas"],
     "pesan": "Menghirup asap atau gas berbahaya perlu penilaian segera di IGD."},
]


def susun():
    return {
        "_meta": {
            "tervalidasi": False,
            "catatan": "DRAF bobot kronologi berdasarkan dokumen uraian dr. Ridhoi. Bobot adalah pendapat ahli yang belum dilatih/diuji; wajib ditinjau dokter. Ubah lewat build_rules.py atau langsung di berkas ini.",
        },
        "negasi": ["tidak", "tak", "bukan", "tanpa", "belum", "gak", "ga", "nggak", "enggak", "ndak"],
        "gabungan": {"batas_konflik": 0.10, "pengali_maks": 12.0, "pengali_min": 0.08},
        "darurat": DARURAT_GLOBAL,
        "luka": {"kelompok": luka_kelompok, "fakta": luka_fakta, "darurat": luka_darurat,
                 "darurat_fakta": luka_darurat_fakta, "peringatan": luka_peringatan},
        "ruam": {"kelompok": ruam_kelompok, "fakta": ruam_fakta, "darurat": ruam_darurat,
                 "darurat_fakta": [], "peringatan": ruam_peringatan},
    }


def tulis_csv(rules, path):
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["modul", "fakta_id", "label", "kata_kunci", "kelas", "pengali", "disetujui_dokter", "catatan_dokter"])
        for modul in ("luka", "ruam"):
            for fid, fd in rules[modul]["fakta"].items():
                kk = "; ".join(fd["kata_kunci"])
                if not fd["bukti"]:
                    w.writerow([modul, fid, fd["label"], kk, "(tidak mengubah peluang; dipakai untuk peringatan/panduan)", "", "", ""])
                for kelas, v in fd["bukti"].items():
                    w.writerow([modul, fid, fd["label"], kk, kelas, v, "", ""])


if __name__ == "__main__":
    aman = Path(__file__).parent
    rules = susun()
    (aman / "kronologi_rules.json").write_text(json.dumps(rules, ensure_ascii=False, indent=1), encoding="utf-8")
    tulis_csv(rules, aman / "bobot_kronologi_untuk_dokter.csv")
    print("ok:", len(luka_fakta), "fakta luka,", len(ruam_fakta), "fakta ruam")
