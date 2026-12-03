# Data Science SQL Project 5 - String, RANK, UNION

## Proje Kurulumu

1. Projeyi **fork** edin ve kendi hesabınıza **clone** edin.
2. Terminal'de proje klasörüne girin.

### Mac / Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Windows
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Veritabanı Kurulumu

Tablolar ve veriler `scripts/setup.sql` dosyasında.

1. PostgreSQL'in bilgisayarınızda kurulu ve çalışır durumda olduğundan emin olun.
2. Tabloları kurun (iki yoldan biri):
   - **pgAdmin ile:** Sol menüde **`postgres`** veritabanına sağ tıklayıp **Query Tool**'u açın (testler bu veritabanına bağlanır). `scripts/setup.sql` dosyasını burada açın ve **tamamını tek seferde** çalıştırın (F5). Komutları tek tek seçip çalıştırmayın.
   - **Terminalden:** `data/question.py` içindeki şifreyi kendi şifrenizle değiştirin, sonra `python scripts/init_db.py` çalıştırın.
3. Tabloların doğru oluştuğundan emin olmak için her tabloya birer `SELECT *` sorgusu atın.

> **Not:** `data/question.py` içindeki `connect_db()` fonksiyonunda veritabanı bağlantı bilgileri var.
> Localinizde test ederken kendi bilgilerinizle değiştirin.
> **Pushlarken bu bilgileri varsayılan haliyle bırakın.**

> **Not:** `setup.sql` her çalıştığında tabloları silip baştan kurar; tekrar çalıştırmak güvenlidir. Testler beklenmedik şekilde kalıyorsa, aynı satırlar iki kez görünüyorsa ya da başka projenin tabloları karıştıysa `setup.sql`'in **tamamını** yeniden çalıştırman yeterli. Testi çalıştırdığında tablolardaki satır sayısı yanlışsa çıktı da seni uyarır.

## Başlangıç Ayarları

1. **`tests/test_question.py`** — Dosyanın başındaki `USER_ID = 0` satırına **kendi Kaizu ID'ni** yaz (Profile → Settings → User ID). Yazmazsan skorun gönderilmez.
2. **`data/question.py`** — `connect_db()` fonksiyonundaki veritabanı şifresini kendi local PostgreSQL şifrenizle değiştirin. **Pushlarken varsayılan haliyle bırakın.**

## Çalışma Şekli

- Sadece `data/question.py` dosyasında çalışın.
- Her fonksiyon içindeki boş `cursor.execute('')` satırına SQL sorgunuzu yazın.
- Diğer dosyaları değiştirmeyin (`tests/test_question.py` içindeki `USER_ID` satırı hariç).

## Testleri Çalıştırma

```bash
python watch.py
```

Bu komut dosya değişikliklerini izler ve her kaydettiğinizde testleri otomatik çalıştırır. **Skorunu Kaizu'ya da gönderir.**

Tek seferlik çalıştırmak için:
```bash
python tests/test_question.py
```

> ⚠️ **Skorun Kaizu'ya gitmesi için** testleri yukarıdaki iki komuttan biriyle çalıştır.
> `pytest` komutu ya da VS Code'un test butonu sadece testleri çalıştırır, **skoru göndermez.**
> Göndermeden önce `tests/test_question.py` dosyasının başındaki `USER_ID`'nin kendi ID'n olduğundan emin ol.

## Tablolar

### customers
| Sütun | Tip |
|-------|-----|
| customer_id | SERIAL (PK) |
| full_name | VARCHAR(100) |
| email | VARCHAR(100) — NULL olabilir |
| signup_date | DATE |

### orders
| Sütun | Tip |
|-------|-----|
| order_id | SERIAL (PK) |
| customer_id | INT (FK -> customers) |
| order_date | DATE |
| total_amount | NUMERIC(10,2) |
| status | VARCHAR(20) |

### products
| Sütun | Tip |
|-------|-----|
| product_id | SERIAL (PK) |
| product_name | VARCHAR(100) |
| price | NUMERIC(10,2) |
| category | VARCHAR(50) — NULL olabilir |

## Sorular

### Bölüm 1: String Fonksiyonlar ve COALESCE

1. **customers** tablosundaki `NULL` emailleri `'unknown@example.com'` ile değiştir. (`UPDATE` sorgusu — değer döndürmez)

   > **İpucu:** `UPDATE tablo SET sütun = yeni_değer WHERE koşul;` — `WHERE` yazmazsan tablodaki **tüm** satırlar değişir.

2. Email adresi içinde **'@' işareti geçmeyen** kayıtları bul. (Tüm sütunlar)

3. **customers** tablosundan müşterinin ismini ve isminin **ilk 3 harfini** `short_name` ismiyle getir. (`full_name`, `short_name`)

4. **customers** tablosundan müşterinin ismini ve emailinin **@ işaretinin sağ tarafını** (domain) getir. (`full_name`, `domain` — @ içermeyen emaillerde ne döndüğü önemli değil)

5. Tüm müşterilerin **isim ile emaili** birleştirerek `full_info` ismiyle döndür. Format: `'isim - email'` (Tek sütun: `full_info` — `CONCAT` ile ya da `||` operatörüyle birleştirebilirsin)

6. **orders** tablosundan tüm tutarları **INTEGER'a** çevirip `order_id` ile birlikte döndür. (`order_id`, `total_amount_int`)

7. Müşterilerin ismini ve emaillerindeki **@ işaretinin kaçıncı karakter** olduğunu `at_position` ismiyle döndür. (`full_name`, `at_position` — saymaya 1'den başla, `POSITION` zaten böyle sayar; @ yoksa 0)

8. **products** tablosundan ürün ismini ve kategorisini `product_category` ismiyle döndür. Kategori **NULL** ise yerine `'Unknown'` göster. Tabloyu güncelleme, sadece `SELECT` ile göster. (`product_name`, `product_category`)

### Bölüm 2: Window Functions

9. **orders** tablosundaki her siparişi `total_amount` değerine göre **büyükten küçüğe** sırala ve sırasını (`RANK`) `rank_by_spend` ismiyle döndür. En yüksek tutar 1 olur, eşit tutarlar aynı sırayı alır. (`customer_id`, `total_amount`, `rank_by_spend`)

10. Siparişlerin **çalışan toplamını** (running total) hesapla: her satırda, o siparişe kadar (`order_id` sırasıyla) tüm siparişlerin `total_amount` toplamı olsun. Müşteri bazında değil, bütün siparişler boyunca tek bir toplam. (`order_id`, `customer_id`, `total_amount`, `running_total`)

    > **İpucu:** `RANK() OVER (ORDER BY ...)` gibi `SUM(sütun) OVER (ORDER BY ...)` da yazılabilir; sıradaki satıra kadar olan satırların toplamını verir.

### Bölüm 3: UNION

11. **Electronics** ve **Appliances** kategorisindeki ürünleri tek listede getir. (`product_name`, `category`)

    > **İpucu:** `UNION`, aynı sütunları seçen iki sorgunun sonucunu alt alta tek listede birleştirir (tekrar eden satırları atar):
    > `SELECT ... FROM products WHERE ... UNION SELECT ... FROM products WHERE ...`

12. Tüm siparişleri ve siparişi olmayan müşterileri tek listede getir. (`customer_id`, `total_amount` — her sipariş bir satır; siparişi olmayan müşteriler de kendi `customer_id`'leriyle birer satır, `total_amount` NULL. `LEFT JOIN` ile ya da `UNION ALL` ile yapılabilir)

---

## İpucu: Ayrı Schema Kullanmak

Localinizdeki PostgreSQL'de başka projelerin tablolarıyla karışmasın istiyorsanız (aynı tablo adları başka projelerde de var), bu projenin tablolarını ayrı bir schema'da tutabilirsiniz:

1. `data/question.py` dosyasının başındaki `schema = 'public'` satırını `schema = 'data5'` yapın.
2. Tabloları kurun (iki yoldan biri):
   - **Terminalden:** `python scripts/init_db.py` — `data5` schema'sını kendisi oluşturur ve tabloları oraya kurar.
   - **pgAdmin ile:** `scripts/setup.sql`'i Query Tool'da açın, en başına şu iki satırı ekleyip tamamını çalıştırın. Bu iki satırı dosyaya **kaydetmeyin** (kaydettiyseniz pushlamadan önce silin):

     ```sql
     CREATE SCHEMA IF NOT EXISTS data5;
     SET search_path TO data5;
     ```
3. Sorgularınızı **schema öneki olmadan** yazın (`data5.` yazmayın). Testler `connect_db()` ile bağlanır ve önce `data5` schema'sına bakar.

pgAdmin'de kendi sorgularınızı denerken Query Tool'un başında bir kez `SET search_path TO data5;` çalıştırın, sonra yine öneksiz yazın.

> Pushlarken `schema = 'data5'` satırını değiştirmenize gerek yok: GitHub'daki otomatik test (CI) `init_db.py` ile tabloları bu schema'da kurar ve testler aynı şekilde çalışır.
