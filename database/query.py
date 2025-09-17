from .connect import get_connect
# from config import conn

conn = get_connect()
conn.autocommit = True


def is_register(chat_id):
    with  conn as db:
        with db.cursor() as dbc:
            try:
                dbc.execute("select * from users where chat_id = %s", (chat_id,))

                return dbc.fetchone()
            except:
                return None


def save_user(chat_id, fullname, phone, lat, long, username=None):
    with  conn as db:
        with db.cursor() as dbc:
            try:
                dbc.execute("""
                    Insert into users (chat_id,fullname,username, phone,lat,long) values(%s,%s,%s,%s,%s,%s);
                    """, (chat_id, fullname, username, phone, lat, long))
                return "Success"
            except:

                return None


def get_foods():
    with conn as db:
        with db.cursor() as dbc:
            dbc.execute("select * from food")
            foods = dbc.fetchall()

    return foods


def get_food(id):
    with conn as db:
        with db.cursor() as dbc:
            dbc.execute("select * from food where id =%s", (id,))
            foods = dbc.fetchone()
    return foods


def save_order(food_id, user_id, quantity, price):
    with conn as db:
        with db.cursor() as dbc:
            dbc.execute("""
        Insert into orders (food_id,user_id,quantity,price,status) values(%s,%s,%s,%s,%s)
    """, (food_id, user_id, quantity, price, "new"))


def is_admin(chat_id):
    try:

        with conn as db:
            with db.cursor() as dbc:
                dbc.execute("select * from users where chat_id = %s", (chat_id,))
                data = dbc.fetchone()

        return data

    except:
        return None


def is_new_foods():
    try:

        with conn as db:
            with db.cursor() as dbc:
                dbc.execute("""
SELECT 
    o.id AS order_id,
    f.name AS food_name,
    u.chat_id AS user_id,
    o.quantity,
    o.price,
    (o.quantity * o.price) AS total_price,
    o.status
FROM orders o
JOIN food f ON o.food_id = f.id
JOIN users u ON o.user_id = u.id
WHERE o.status = 'new';

""")
                data = dbc.fetchall()

        return data

    except:
        return None


def is_progress_foods():
    try:

        with conn as db:
            with db.cursor() as dbc:
                dbc.execute("""
SELECT 
    o.id AS order_id,
    f.name AS food_name,
    u.chat_id AS user_id,
    o.quantity,
    o.price,
    (o.quantity * o.price) AS total_price,
    o.status
FROM orders o
JOIN food f ON o.food_id = f.id
JOIN users u ON o.user_id = u.id
WHERE o.status = 'in_progress';

""")
                data = dbc.fetchall()

        return data

    except:
        return None


def update_order(order_id):
    try:

        with conn as db:
            with db.cursor() as dbc:
                dbc.execute("update orders set status = 'cancel' where id = %s", (order_id,))

        return True

    except:
        return None


def add_food(data: dict):
    try:
        with conn as db:
            with db.cursor() as dbc:
                dbc.execute(
                    "INSERT INTO food (name, description, image, price) VALUES (%s, %s, %s, %s)",
                    (data["name"], data["desc"], data["image"], data["price"])
                )
        print("INSERT bajarildi:", data)
        return True
    except Exception as e:
        print("Xato:", e)
        return None



def get_all_foods():
    with conn as db:
        with db.cursor() as dbc:
            dbc.execute("SELECT id, name, price, description, image FROM food")
            return dbc.fetchall()

def delete_food(food_id: int):
    with conn as db:
        with db.cursor() as dbc:
            dbc.execute("DELETE FROM food WHERE id = %s", (food_id,))
        return True

def update_food_name(food_id, new_name):
    with conn.cursor() as cur:
        cur.execute("UPDATE food SET name=%s WHERE id=%s", (new_name, food_id))
        conn.commit()

def update_food_price(food_id, new_price):
    with conn.cursor() as cur:
        cur.execute("UPDATE food SET price=%s WHERE id=%s", (new_price, food_id))
        conn.commit()

def update_food_desc(food_id, new_desc):
    with conn.cursor() as cur:
        cur.execute("UPDATE food SET description=%s WHERE id=%s", (new_desc, food_id))
        conn.commit()

def update_food_quantity(food_id, new_quantity):
    with conn.cursor() as cur:
        cur.execute("UPDATE food SET quantity=%s WHERE id=%s", (new_quantity, food_id))
        conn.commit()

def update_food_image(food_id, new_image):
    with conn.cursor() as cur:
        cur.execute("UPDATE food SET image=%s WHERE id=%s", (new_image, food_id))
        conn.commit()


def get_all_foods():
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, price, description FROM food")
        return cur.fetchall()

def get_user_orders(user_id):
    with conn.cursor() as dbc:
        dbc.execute("""
            SELECT f.name, f.price, o.quantity, o.created_at
            FROM orders o
            JOIN food f ON o.food_id = f.id
            WHERE o.user_id = %s
            ORDER BY o.created_at DESC
        """, (user_id,))
        return dbc.fetchall()

