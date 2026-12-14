from backend import create_app
from backend.extensions import db
from backend.seeds.seed_kpi import seed_kpi


def reset_db():
    print("Initializing database reset...")
    app = create_app()
    with app.app_context():
        print("Dropping all tables...")
        db.drop_all()

        print("Creating all tables...")
        db.create_all()

        print("Skipping default admin seed. Run: python -m backend.cli bootstrap")

        print("Seeding KPIs...")
        seed_kpi(app=app)

        print("\n✅ Database reset complete! You can now restart your server.")

if __name__ == "__main__":
    reset_db()
