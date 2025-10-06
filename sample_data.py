from models import get_db_connection

def create_sample_data():
    conn = get_db_connection()
    
    # Sample Products
    products = [
        ('P001', 'Laptop', 'High-performance laptop'),
        ('P002', 'Mouse', 'Wireless computer mouse'),
        ('P003', 'Keyboard', 'Mechanical keyboard'),
        ('P004', 'Monitor', '27-inch LED monitor')
    ]
    
    # Sample Locations
    locations = [
        ('L001', 'Main Warehouse', '123 Main St'),
        ('L002', 'Store A', '456 Oak Ave'),
        ('L003', 'Store B', '789 Pine Rd'),
        ('L004', 'Returns Area', 'Main Warehouse Back')
    ]
    
    # Insert sample data
    conn.executemany('INSERT OR IGNORE INTO Product VALUES (?, ?, ?)', products)
    conn.executemany('INSERT OR IGNORE INTO Location VALUES (?, ?, ?)', locations)
    
    conn.commit()
    conn.close()
    print("Sample data created successfully!")

if __name__ == '__main__':
    create_sample_data()