import datetime
from collections import Counter
from decimal import Decimal
import sys
import os
import requests
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import pytest
from data.question import (
    clean_null_emails,
    find_invalid_emails,
    get_first_3_letters_of_names,
    get_email_domains,
    concat_name_and_email,
    cast_total_amount_to_integer,
    find_at_position_in_email,
    fill_null_product_category,
    rank_customers_by_spending,
    running_total_per_customer,
    get_electronics_and_appliances,
    get_orders_with_missing_customers,
)
from data.question import connect_db


# Q1: NULL emailleri 'unknown@example.com' ile değiştir (UPDATE)
# ─────────────────────────────────────────────
# Kaizu ID'n — Profile → Settings → User ID
# Skorunun Kaizu'ya gitmesi için 0 yerine kendi ID'ni yaz.
# ─────────────────────────────────────────────
USER_ID = 0  # ← BURAYI DEĞİŞTİR


# ─────────────────────────────────────────────
# Kurulum kontrolü (skoru etkilemez, sadece uyarır):
# setup.sql yarım ya da birden fazla kez çalıştırılırsa tablolardaki satır
# sayısı değişir ve testler anlamsız hatalar verir.
# ─────────────────────────────────────────────
BEKLENEN_SATIR = {"customers": 8, "orders": 5, "products": 6}


def veri_kontrolu():
    from data.question import connect_db
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute(
            """SELECT table_schema FROM information_schema.tables
               WHERE table_type = 'BASE TABLE' AND table_name = ANY(%s)
               GROUP BY table_schema HAVING COUNT(DISTINCT table_name) = %s""",
            (list(BEKLENEN_SATIR), len(BEKLENEN_SATIR)),
        )
        semalar = [r[0] for r in cur.fetchall()]
        durum = {}
        for sema in semalar:
            sayilar = {}
            for tablo in BEKLENEN_SATIR:
                cur.execute(f'SELECT COUNT(*) FROM "{sema}"."{tablo}"')
                sayilar[tablo] = cur.fetchone()[0]
            if sayilar == BEKLENEN_SATIR:
                conn.close()
                return None
            durum[sema] = sayilar
        conn.close()
    except Exception as e:
        return f"\n⚠️  Veritabanına bağlanılamadı: {e}\n   data/question.py içindeki connect_db() bilgilerini (şifreni) kontrol et."
    if not durum:
        return "\n⚠️  Proje tabloları veritabanında bulunamadı. Önce scripts/setup.sql dosyasının tamamını çalıştır."
    satirlar = ["", "⚠️  Tablolardaki satır sayısı beklenenden farklı:"]
    for sema, sayilar in durum.items():
        farklar = [f"{t} {s} (olması gereken {BEKLENEN_SATIR[t]})" for t, s in sayilar.items() if s != BEKLENEN_SATIR[t]]
        satirlar.append(f"   [{sema}] " + ", ".join(farklar))
    satirlar.append("   Kurulum birden fazla kez ya da yarım çalıştırılmış olabilir.")
    satirlar.append("   scripts/setup.sql dosyasının TAMAMINI yeniden çalıştır (tabloları silip baştan kurar), sonra testleri tekrar çalıştır.")
    return "\n".join(satirlar)


def _db(sql):
    """Testin kendi kontrol sorgusu için yardımcı (UPDATE sonrası tabloyu okumak vb.)."""
    conn = connect_db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall() if cur.description else None
        conn.commit()
        return rows
    finally:
        conn.close()


# Q1 sonrası müşteri emailleri (setup.sql verisi)
EXPECTED_EMAILS = {
    'Ali Veli': 'ali@example.com',
    'Ayşe Yılmaz': 'ayse@example.com',
    'Mehmet Can': 'mehmet@example.com',
    'Zeynep Ak': 'unknown@example.com',
    'Deniz Yıldız': 'denizyildiz.com',
    'Elif Kaya': 'elif@gmail.com',
    'Can Öztürk': 'unknown@example.com',
    'Selin Arslan': 'selinarslan.net',
}
# Başlangıçta emaili NULL olan müşteriler. Q1 çalışmadıysa (ör. tek test seçildiyse)
# bu ikisinin emaili NULL kalır; diğer testler bu durumda da cezalandırmaz.
NULL_EMAIL_CUSTOMERS = ('Zeynep Ak', 'Can Öztürk')


# Q1: NULL emailleri 'unknown@example.com' ile değiştir (UPDATE)
def test_clean_null_emails():
    # Başlangıç durumunu kur: emaili NULL olması gereken iki müşteri NULL olsun
    _db("UPDATE customers SET email = NULL WHERE full_name IN ('Zeynep Ak', 'Can Öztürk');")
    assert clean_null_emails() is None
    emails = dict(_db("SELECT full_name, email FROM customers;"))
    # Sadece NULL olanlar değişmeli; diğer emailler aynı kalmalı.
    # (Diğer emailler bozulduysa scripts/setup.sql'in tamamını yeniden çalıştır.)
    assert emails == EXPECTED_EMAILS


# Q2: @ işareti geçmeyen emailleri bul (tüm sütunlar)
def test_find_invalid_emails():
    result = find_invalid_emails()
    assert isinstance(result, list)
    assert all(len(r) == 4 for r in result)
    assert set(result) == {
        (5, 'Deniz Yıldız', 'denizyildiz.com', datetime.date(2023, 4, 1)),
        (8, 'Selin Arslan', 'selinarslan.net', datetime.date(2023, 7, 5)),
    }
    assert len(result) == 2


# Q3: İsimlerin ilk 3 harfi (full_name, short_name)
def test_get_first_3_letters_of_names():
    result = get_first_3_letters_of_names()
    assert isinstance(result, list)
    assert all(len(r) == 2 for r in result)
    assert len(result) == 8
    assert {r[0]: r[1] for r in result} == {
        'Ali Veli': 'Ali',
        'Ayşe Yılmaz': 'Ayş',
        'Mehmet Can': 'Meh',
        'Zeynep Ak': 'Zey',
        'Deniz Yıldız': 'Den',
        'Elif Kaya': 'Eli',
        'Can Öztürk': 'Can',
        'Selin Arslan': 'Sel',
    }


# Q4: Email domain (full_name, domain)
def test_get_email_domains():
    result = get_email_domains()
    assert isinstance(result, list)
    assert all(len(r) == 2 for r in result)
    domains = {r[0]: r[1] for r in result}
    assert domains.get('Ali Veli') == 'example.com'
    assert domains.get('Ayşe Yılmaz') == 'example.com'
    assert domains.get('Mehmet Can') == 'example.com'
    assert domains.get('Elif Kaya') == 'gmail.com'
    for name in NULL_EMAIL_CUSTOMERS:  # Q1 sonrası unknown@example.com
        assert name in domains and domains[name] in ('example.com', None)
    # '@' içermeyen emaillerin (Deniz, Selin) domain değeri kontrol edilmiyor


# Q5: İsim + email birleştir (full_info: 'isim - email')
def test_concat_name_and_email():
    result = concat_name_and_email()
    assert isinstance(result, list)
    assert all(len(r) == 1 for r in result), "Tek sütun bekleniyor: full_info ('isim - email')"
    assert len(result) == 8
    infos = [r[0] for r in result]
    expected = {f'{n} - {e}' for n, e in EXPECTED_EMAILS.items() if n not in NULL_EMAIL_CUSTOMERS}
    assert expected <= set(infos)
    # Zeynep Ak ve Can Öztürk: Q1 sonrası '... - unknown@example.com' (Q1 çalışmadıysa NULL)
    others = [v for v in infos if v not in expected]
    allowed = {f'{n} - unknown@example.com' for n in NULL_EMAIL_CUSTOMERS} | {f'{n} - ' for n in NULL_EMAIL_CUSTOMERS} | {None}
    assert len(others) == 2 and all(v in allowed for v in others)


# Q6: total_amount INTEGER'a çevir (order_id, total_amount_int)
def test_cast_total_amount_to_integer():
    result = cast_total_amount_to_integer()
    assert isinstance(result, list)
    assert all(len(r) == 2 for r in result)
    assert len(result) == 5
    assert {r[0]: r[1] for r in result} == {1: 500, 2: 150, 3: 300, 4: 300, 5: 120}
    assert all(isinstance(r[1], int) for r in result), "total_amount_int INTEGER tipinde olmalı (CAST ... AS INTEGER)"


# Q7: @ işaretinin pozisyonu (full_name, at_position) — POSITION 1'den başlar, yoksa 0
def test_find_at_position_in_email():
    result = find_at_position_in_email()
    assert isinstance(result, list)
    assert all(len(r) == 2 for r in result)
    assert len(result) == 8
    positions = {r[0]: r[1] for r in result}
    assert {k: v for k, v in positions.items() if k not in NULL_EMAIL_CUSTOMERS} == {
        'Ali Veli': 4,
        'Ayşe Yılmaz': 5,
        'Mehmet Can': 7,
        'Deniz Yıldız': 0,
        'Elif Kaya': 5,
        'Selin Arslan': 0,
    }
    for name in NULL_EMAIL_CUSTOMERS:  # unknown@example.com -> 8
        assert name in positions and positions[name] in (8, None)
    assert isinstance(positions['Ali Veli'], int)


# Q8: NULL kategorileri 'Unknown' ile değiştir (product_name, product_category)
def test_fill_null_product_category():
    result = fill_null_product_category()
    assert isinstance(result, list)
    assert all(len(r) == 2 for r in result)
    assert len(result) == 6
    assert {r[0]: r[1] for r in result} == {
        'Laptop': 'Electronics',
        'Tablet': 'Electronics',
        'Buzdolabı': 'Appliances',
        'Mouse': 'Unknown',
        'Kulaklık': 'Unknown',
        'Çalışma Masası': 'Furniture',
    }


# Q9: Sipariş tutarına göre RANK (customer_id, total_amount, rank_by_spend)
# İki sipariş 300.00 ile eşit: RANK ikisine de 2 verir, sonraki sıra 4 olur (3 atlanır).
def test_rank_customers_by_spending():
    result = rank_customers_by_spending()
    assert isinstance(result, list)
    assert all(len(r) == 3 for r in result)
    assert len(result) == 5
    assert sorted(tuple(r) for r in result) == sorted([
        (1, Decimal('500.00'), 1),
        (3, Decimal('300.00'), 2),
        (1, Decimal('300.00'), 2),
        (2, Decimal('150.00'), 4),
        (6, Decimal('120.40'), 5),
    ])


# Q10: Running total, order_id sırasına göre (order_id, customer_id, total_amount, running_total)
def test_running_total_per_customer():
    result = running_total_per_customer()
    assert isinstance(result, list)
    assert all(len(r) == 4 for r in result)
    assert len(result) == 5
    assert sorted(tuple(r) for r in result) == [
        (1, 1, Decimal('500.00'), Decimal('500.00')),
        (2, 2, Decimal('150.00'), Decimal('650.00')),
        (3, 3, Decimal('300.00'), Decimal('950.00')),
        (4, 1, Decimal('300.00'), Decimal('1250.00')),
        (5, 6, Decimal('120.40'), Decimal('1370.40')),
    ]


# Q11: Electronics + Appliances ürünleri (product_name, category)
def test_get_electronics_and_appliances():
    result = get_electronics_and_appliances()
    assert isinstance(result, list)
    assert all(len(r) == 2 for r in result)
    assert len(result) == 3
    assert set(tuple(r) for r in result) == {
        ('Laptop', 'Electronics'),
        ('Tablet', 'Electronics'),
        ('Buzdolabı', 'Appliances'),
    }


# Q12: Tüm siparişler + siparişi olmayan müşteriler (customer_id, total_amount)
def test_get_orders_with_missing_customers():
    result = get_orders_with_missing_customers()
    assert isinstance(result, list)
    assert all(len(r) == 2 for r in result)
    assert len(result) == 9
    assert Counter(tuple(r) for r in result) == Counter([
        (1, Decimal('500.00')),
        (2, Decimal('150.00')),
        (3, Decimal('300.00')),
        (1, Decimal('300.00')),
        (6, Decimal('120.40')),
        (4, None),
        (5, None),
        (7, None),
        (8, None),
    ])


def send_post_request(url: str, data: dict, headers: dict = None):
    try:
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err} - Status Code: {response.status_code}")
    except Exception as err:
        print(f"Other error occurred: {err}")


class ResultCollector:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            if report.passed:
                self.passed += 1
            elif report.failed:
                self.failed += 1


def run_tests():
    collector = ResultCollector()
    pytest.main(["tests"], plugins=[collector])
    uyari = veri_kontrolu()
    if uyari:
        print(uyari)
    total = collector.passed + collector.failed
    print(f"\nToplam Başarılı: {collector.passed}")
    print(f"Toplam Başarısız: {collector.failed}")

    if total == 0:
        print("Hiç test çalıştırılmadı.")
        return

    user_score = round((collector.passed / total) * 100, 2)
    print(f"Skor: {user_score}")

    if USER_ID == 0:
        print("\n⚠️  USER_ID=0 — tests/test_question.py dosyasının başına kendi Kaizu ID'ni yazmadın, skor gönderilmeyecek.")
        return

    url = "https://kaizu-api-8cd10af40cb3.herokuapp.com/projectLog"
    payload = {
        "user_id": USER_ID,
        "project_id": 38,
        "user_score": user_score,
        "is_auto": False
    }
    headers = {"Content-Type": "application/json"}
    send_post_request(url, payload, headers)


if __name__ == "__main__":
    run_tests()
