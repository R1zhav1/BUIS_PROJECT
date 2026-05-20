"""
Система управления автосервисом «АвтоМастер»
Автоматизация записи автомобилей и учёта ремонтных работ
"""

import json
import os
from datetime import datetime

# ──────────────────────────────────────────────
#  ПРАЙС-ЛИСТ УСЛУГ
# ──────────────────────────────────────────────
SERVICES = {
    "1":  {"name": "Замена масла и фильтра",        "price": 800,  "duration": 1},
    "2":  {"name": "Диагностика двигателя",          "price": 1200, "duration": 2},
    "3":  {"name": "Замена тормозных колодок",       "price": 2500, "duration": 3},
    "4":  {"name": "Развал-схождение",               "price": 1500, "duration": 2},
    "5":  {"name": "Замена свечей зажигания",        "price": 600,  "duration": 1},
    "6":  {"name": "Замена ремня ГРМ",               "price": 4500, "duration": 5},
    "7":  {"name": "Кузовной ремонт (1 элемент)",    "price": 6000, "duration": 8},
    "8":  {"name": "Покраска (1 элемент)",            "price": 8000, "duration": 8},
    "9":  {"name": "Замена аккумулятора",            "price": 500,  "duration": 1},
    "10": {"name": "Промывка топливной системы",     "price": 2000, "duration": 2},
}

RECORDS_FILE = "autoservice.json"


# ──────────────────────────────────────────────
#  РАБОТА С ДАННЫМИ
# ──────────────────────────────────────────────

def load_records():
    """Загружает записи из JSON-файла."""
    if os.path.exists(RECORDS_FILE):
        with open(RECORDS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_records(records):
    """Сохраняет все записи в JSON-файл."""
    with open(RECORDS_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


# ──────────────────────────────────────────────
#  ОТОБРАЖЕНИЕ
# ──────────────────────────────────────────────

def print_services():
    """Выводит прайс-лист услуг."""
    print("\n" + "=" * 56)
    print("        ПРАЙС-ЛИСТ УСЛУГ «АвтоМастер»")
    print("=" * 56)
    print(f"  {'№':<4} {'Услуга':<35} {'Цена':>7}  {'Часы':>4}")
    print("-" * 56)
    for code, svc in SERVICES.items():
        print(f"  {code:<4} {svc['name']:<35} {svc['price']:>6}р  {svc['duration']:>3}ч")
    print("=" * 56)


def print_order_card(rec):
    """Печатает карточку заказ-наряда."""
    status_label = {"новый": "НОВЫЙ", "в работе": "В РАБОТЕ", "выполнен": "ВЫПОЛНЕН"}
    print("\n" + "=" * 56)
    print(f"    ЗАКАЗ-НАРЯД № {rec['id']}  [{status_label.get(rec['status'], rec['status'])}]")
    print("=" * 56)
    print(f"  Клиент:     {rec['owner']}")
    print(f"  Автомобиль: {rec['car_brand']} {rec['car_model']}  ({rec['car_year']} г.)")
    print(f"  Гос. номер: {rec['plate']}")
    print(f"  Дата записи: {rec['date_in']}")
    print("-" * 56)
    print(f"  {'Услуга':<35} {'Цена':>8}")
    print("-" * 56)
    for svc in rec["services"]:
        print(f"  {svc['name']:<35} {svc['price']:>6} р.")
    print("-" * 56)
    total_hours = sum(s["duration"] for s in rec["services"])
    print(f"  {'Итого работ:':<35} {rec['total']:>6} р.")
    print(f"  Примерное время: {total_hours} ч.")
    if rec.get("comment"):
        print(f"  Примечание: {rec['comment']}")
    print("=" * 56)


# ──────────────────────────────────────────────
#  ОСНОВНЫЕ ФУНКЦИИ
# ──────────────────────────────────────────────

def new_record(records):
    """Создаёт новую запись автомобиля на сервис."""
    print("\n──── НОВАЯ ЗАПИСЬ ────")

    owner     = input("ФИО владельца: ").strip() or "Не указан"
    car_brand = input("Марка автомобиля: ").strip() or "Не указана"
    car_model = input("Модель: ").strip() or "Не указана"
    car_year  = input("Год выпуска: ").strip() or "—"
    plate     = input("Гос. номер: ").strip().upper() or "—"
    comment   = input("Примечание (жалоба клиента): ").strip()

    chosen = []
    print("\nДобавьте услуги (0 — завершить):")
    while True:
        print_services()
        code = input("Номер услуги (0 — готово): ").strip()
        if code == "0":
            if not chosen:
                print("Добавьте хотя бы одну услугу.")
                continue
            break
        if code not in SERVICES:
            print("Неверный номер. Попробуйте ещё раз.")
            continue
        svc = SERVICES[code]
        chosen.append({
            "name":     svc["name"],
            "price":    svc["price"],
            "duration": svc["duration"],
        })
        print(f"  + Добавлено: {svc['name']} — {svc['price']} р.")

    total = sum(s["price"] for s in chosen)

    record = {
        "id":        len(records) + 1,
        "owner":     owner,
        "car_brand": car_brand,
        "car_model": car_model,
        "car_year":  car_year,
        "plate":     plate,
        "comment":   comment,
        "date_in":   datetime.now().strftime("%d.%m.%Y %H:%M"),
        "services":  chosen,
        "total":     total,
        "status":    "новый",
    }

    records.append(record)
    save_records(records)
    print_order_card(record)
    print("  Запись успешно создана и сохранена!\n")
    return records


def list_records(records):
    """Выводит список всех записей."""
    if not records:
        print("\nЗаписей пока нет.")
        return

    statuses = {"новый": "[NEW]", "в работе": "[WIP]", "выполнен": "[OK] "}
    print("\n" + "=" * 68)
    print("                    СПИСОК ЗАКАЗОВ")
    print("=" * 68)
    print(f"  {'Nr':<4} {'Владелец':<18} {'Авто':<18} {'Номер':<10} {'Сумма':>7}  Ст.")
    print("-" * 68)
    for r in records:
        auto = f"{r['car_brand']} {r['car_model']}"
        icon = statuses.get(r["status"], "?")
        print(f"  {r['id']:<4} {r['owner']:<18} {auto:<18} {r['plate']:<10} {r['total']:>5}р. {icon}")
    print("=" * 68)


def view_record(records):
    """Просматривает подробную карточку одного заказа."""
    if not records:
        print("\nЗаписей нет.")
        return
    list_records(records)
    num = input("\nВведите номер заказа для просмотра: ").strip()
    match = [r for r in records if str(r["id"]) == num]
    if not match:
        print("Заказ не найден.")
        return
    print_order_card(match[0])


def update_status(records):
    """Меняет статус заказа."""
    if not records:
        print("\nЗаписей нет.")
        return
    list_records(records)
    num = input("\nНомер заказа для обновления статуса: ").strip()

    for rec in records:
        if str(rec["id"]) == num:
            print(f"\nТекущий статус: {rec['status']}")
            print("  1. Новый")
            print("  2. В работе")
            print("  3. Выполнен")
            choice = input("Новый статус (1/2/3): ").strip()
            status_map = {"1": "новый", "2": "в работе", "3": "выполнен"}
            if choice in status_map:
                rec["status"] = status_map[choice]
                save_records(records)
                print(f"  Статус изменён на: {rec['status']}")
            else:
                print("Неверный ввод.")
            return

    print("Заказ не найден.")


def statistics(records):
    """Выводит статистику по заказам."""
    if not records:
        print("\nНет данных для статистики.")
        return

    total_revenue = sum(r["total"] for r in records)
    done    = [r for r in records if r["status"] == "выполнен"]
    in_work = [r for r in records if r["status"] == "в работе"]
    new     = [r for r in records if r["status"] == "новый"]
    avg     = total_revenue / len(records)

    svc_count = {}
    for r in records:
        for s in r["services"]:
            svc_count[s["name"]] = svc_count.get(s["name"], 0) + 1
    top_svc = max(svc_count, key=svc_count.get) if svc_count else "—"

    print("\n" + "=" * 44)
    print("           СТАТИСТИКА СЕРВИСА")
    print("=" * 44)
    print(f"  Всего заказов:       {len(records):>5}")
    print(f"    [NEW] Новых:       {len(new):>5}")
    print(f"    [WIP] В работе:    {len(in_work):>5}")
    print(f"    [OK]  Выполненных: {len(done):>5}")
    print("-" * 44)
    print(f"  Общая выручка:    {total_revenue:>8} р.")
    print(f"  Средний чек:      {avg:>8.0f} р.")
    print(f"  Топ услуга:  {top_svc}")
    print("=" * 44)


# ──────────────────────────────────────────────
#  ГЛАВНЫЙ ЦИКЛ
# ──────────────────────────────────────────────

def main():
    records = load_records()

    print("\n+==========================================+")
    print("|   Автосервис «АвтоМастер»                |")
    print("|   Система управления заказами            |")
    print("+==========================================+")

    while True:
        print("\n---- ГЛАВНОЕ МЕНЮ ----")
        print("  1. Новая запись автомобиля")
        print("  2. Список заказов")
        print("  3. Просмотр заказ-наряда")
        print("  4. Изменить статус заказа")
        print("  5. Статистика")
        print("  0. Выход")

        choice = input("\nВаш выбор: ").strip()

        if choice == "1":
            records = new_record(records)
        elif choice == "2":
            list_records(records)
        elif choice == "3":
            view_record(records)
        elif choice == "4":
            update_status(records)
        elif choice == "5":
            statistics(records)
        elif choice == "0":
            print("\nДо свидания! Удачи на дороге.\n")
            break
        else:
            print("Неверный ввод. Попробуйте ещё раз.")


if __name__ == "__main__":
    main()
