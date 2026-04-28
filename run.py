import os
from app import create_app, db
from app.models import User, Warehouse, Location, Category, Product, Supplier

app = create_app(os.getenv('FLASK_CONFIG') or 'default')

@app.shell_context_processor
def make_shell_context():
    return dict(
        db=db, 
        User=User, 
        Warehouse=Warehouse, 
        Location=Location, 
        Category=Category, 
        Product=Product, 
        Supplier=Supplier
    )

@app.cli.command()
def initdb():
    """Initialize the database."""
    db.create_all()
    
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', password='admin123', role='admin')
        db.session.add(admin)
        db.session.commit()
        print('Admin user created: admin/admin123')
    
    print('Database initialized.')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(username='admin', password='admin123', role='admin')
            db.session.add(admin)
            db.session.commit()
            print('Admin user created: admin/admin123')
    
    app.run(debug=True, host='0.0.0.0', port=5000)
