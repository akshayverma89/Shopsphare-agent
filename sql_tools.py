import sqlite3
from config import SQL_DB

def _get_conn():
    # read-only connection: agent galti se bhi data change nahi kar sakta
    conn = sqlite3.connect(f"file:{SQL_DB.as_posix()}?mode=ro",
                        uri=True   )
    conn.row_factory = sqlite3.Row    ## row ko dict jaisa use kar sakte hain
    return conn

# for order id
def get_order(order_id: str):
    conn = _get_conn()
    row = conn.execute(
        "SELECT * FROM orders WHERE order_id = ?", (order_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None

# for coustomer history
def get_customer_history(customer_id: str):
    conn = _get_conn()
    
    customer = conn.execute(
        "SELECT * FROM customers WHERE customer_id = ?", (customer_id,)
    ).fetchone()
    if customer is None:
        conn.close()
        return None
    
    orders = conn.execute(
        "SELECT * FROM orders WHERE customer_id = ? ORDER BY order_date DESC",(customer_id,),
    ).fetchall()

    tickets = conn.execute(
        "SELECT * FROM tickets WHERE customer_id = ? ORDER BY created_on DESC",
        (customer_id,),
    ).fetchall()
    conn.close()

    return{
        "customer": dict(customer),
        "orders": [dict(o) for o in orders],
        "tickets": [dict(t) for t in tickets],
    }

if __name__ == "__main__":
    print(get_order("SS-ORD-50012"))
    print(get_order("SS-ORD-99999"))            # None aana chahiye
    history = get_customer_history("CUST-1036")
    print(history["customer"])
    print("orders:", len(history["orders"]), "| tickets:", len(history["tickets"]))