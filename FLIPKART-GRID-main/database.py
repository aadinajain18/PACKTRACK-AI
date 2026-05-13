import sqlite3
import datetime

DB_NAME = "packtrack.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Packages table
    c.execute('''
        CREATE TABLE IF NOT EXISTS packages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            unique_id TEXT UNIQUE,
            created_at TIMESTAMP
        )
    ''')
    # Items table
    c.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            package_id TEXT,
            name TEXT,
            brand TEXT,
            pack_size TEXT,
            mfg_date TEXT,
            exp_date TEXT,
            mrp TEXT,
            status TEXT,
            score_percentage TEXT,
            FOREIGN KEY(package_id) REFERENCES packages(unique_id)
        )
    ''')
    conn.commit()
    conn.close()

def create_package():
    # generate unique ID like PKG-20260503174522
    now = datetime.datetime.now()
    unique_id = f"PKG-{now.strftime('%Y%m%d-%H%M%S')}"
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO packages (unique_id, created_at) VALUES (?, ?)", (unique_id, now))
    conn.commit()
    conn.close()
    return unique_id

def save_item(package_id, item_data, image_path=""):
    if not package_id:
        return
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO items (package_id, name, brand, pack_size, mfg_date, exp_date, mrp, status, score_percentage, image_path, corrected_label)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        package_id,
        item_data.get('name', 'Unknown'),
        item_data.get('brand', 'N/A'),
        item_data.get('pack_size', 'N/A'),
        item_data.get('mfg_date', 'N/A'),
        item_data.get('exp_date', 'N/A'),
        item_data.get('mrp', 'N/A'),
        item_data.get('status', 'N/A'),
        item_data.get('score', 'N/A'),
        image_path,
        ""
    ))
    item_id = c.lastrowid
    conn.commit()
    conn.close()
    return item_id

def submit_feedback(item_id, corrected_label):
    import shutil
    import os
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    item = dict(c.fetchone())
    
    # Update Database
    c.execute("UPDATE items SET corrected_label = ? WHERE id = ?", (corrected_label, item_id))
    conn.commit()
    conn.close()
    
    # Move image to training folder for YOLOv8 retraining
    if item['image_path'] and os.path.exists(item['image_path']):
        filename = os.path.basename(item['image_path'])
        # Save to training_data/images
        train_img_path = os.path.join("training_data", "images", filename)
        shutil.copy(item['image_path'], train_img_path)
        
        # Save label text file (YOLO format requires a mapping, but for now we save the raw string label)
        train_label_path = os.path.join("training_data", "labels", filename.replace(".jpg", ".txt").replace(".png", ".txt"))
        with open(train_label_path, "w") as f:
            f.write(corrected_label)
            
    return True

def get_all_records():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # Get packages
    c.execute("SELECT * FROM packages ORDER BY created_at DESC")
    packages = [dict(row) for row in c.fetchall()]
    
    # Get items for each package
    for pkg in packages:
        c.execute("SELECT * FROM items WHERE package_id = ?", (pkg['unique_id'],))
        # Use 'scanned_items' instead of 'items' to avoid Jinja2 dict.items() method collision
        pkg['scanned_items'] = [dict(row) for row in c.fetchall()]
        
    conn.close()
    return packages

# Initialize the DB immediately when imported
init_db()
