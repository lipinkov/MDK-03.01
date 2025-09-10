
import json
import os
from datetime import datetime

DATA_FILE = "tasks.json"  # сюда кладёт список задач


def load_tasks():
    # берёт задачи из файла, если файла нет — возвращает пустой список
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        # если файл битый — начинаем с пустого списка
        return []


def save_tasks(tasks):
    # пишет список задач в файл (перезаписывает)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)


def new_id(tasks):
    # отдаёт новый id: берёт максимум и +1, если задач нет — 1
    return (max([t["id"] for t in tasks]) + 1) if tasks else 1


def add_task(tasks, title):
    # добавляет новую задачу с полями: id, текст, статус, даты
    t = {
        "id": new_id(tasks),
        "title": title.strip(),
        "done": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "updated_at": None
    }
    tasks.append(t)
    save_tasks(tasks)
    return t


def list_tasks(tasks, show_all=True):
    # печатает задачи; если show_all=False — показывает только невыполненные
    if not tasks:
        print("список пуст")
        return
    for t in tasks:
        if not show_all and t["done"]:
            continue
        status = "✓" if t["done"] else "·"
        print(f'{t["id"]:>3} | {status} | {t["title"]} '
              f'({"upd " + t["updated_at"] if t["updated_at"] else "new " + t["created_at"]})')


def toggle_done(tasks, task_id, done=True):
    # отмечает задачу выполненной/невыполненной
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = bool(done)
            t["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            save_tasks(tasks)
            return t
    return None


def delete_task(tasks, task_id):
    # удаляет задачу по id
    idx = None
    for i, t in enumerate(tasks):
        if t["id"] == task_id:
            idx = i
            break
    if idx is None:
        return False
    tasks.pop(idx)
    save_tasks(tasks)
    return True


def edit_task(tasks, task_id, new_title):
    # переименовывает задачу
    for t in tasks:
        if t["id"] == task_id:
            t["title"] = new_title.strip()
            t["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            save_tasks(tasks)
            return t
    return None


def clear_done(tasks):
    # убирает все выполненные задачи
    left = [t for t in tasks if not t["done"]]
    changed = len(left) != len(tasks)
    if changed:
        save_tasks(left)
    return left, changed


def menu():
    # показывает пункты меню
    print("\n==== TO-DO ====")
    print("1) показать все")
    print("2) показать только невыполненные")
    print("3) добавить задачу")
    print("4) отметить выполненной")
    print("5) снять отметку (сделать невыполненной)")
    print("6) переименовать задачу")
    print("7) удалить задачу")
    print("8) убрать все выполненные")
    print("0) выход")


def ask_int(msg):
    # берёт целое число из ввода
    try:
        return int(input(msg).strip())
    except Exception:
        return None


def main():
    tasks = load_tasks()
    while True:
        menu()
        choice = input("выбор: ").strip()

        if choice == "1":
            list_tasks(tasks, show_all=True)

        elif choice == "2":
            list_tasks(tasks, show_all=False)

        elif choice == "3":
            title = input("текст задачи: ").strip()
            if not title:
                print("пустой текст — не добавляет")
                continue
            t = add_task(tasks, title)
            print(f'добавлено: {t["id"]} | {t["title"]}')

        elif choice == "4":
            task_id = ask_int("id задачи: ")
            if not task_id:
                print("некорректный id")
                continue
            t = toggle_done(tasks, task_id, True)
            print("ок" if t else "не найдено")

        elif choice == "5":
            task_id = ask_int("id задачи: ")
            if not task_id:
                print("некорректный id")
                continue
            t = toggle_done(tasks, task_id, False)
            print("ок" if t else "не найдено")

        elif choice == "6":
            task_id = ask_int("id задачи: ")
            if not task_id:
                print("некорректный id")
                continue
            new_title = input("новый текст: ").strip()
            if not new_title:
                print("пустой текст — не меняет")
                continue
            t = edit_task(tasks, task_id, new_title)
            print("ок" if t else "не найдено")

        elif choice == "7":
            task_id = ask_int("id задачи: ")
            if not task_id:
                print("некорректный id")
                continue
            ok = delete_task(tasks, task_id)
            if ok:
                tasks = load_tasks()  # перечитывает файл на всякий
            print("ок" if ok else "не найдено")

        elif choice == "8":
            tasks, changed = clear_done(tasks)
            print("убраны выполненные" if changed else "нечего убирать")

        elif choice == "0":
            print("пока")
            break

        else:
            print("не знает такой пункт")


if __name__ == "__main__":
    main()
