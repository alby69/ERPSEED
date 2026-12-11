"""
Seed iniziale per il database.
Crea l'utente owner e il primo tenant.
"""
from datetime import datetime

from backend import create_app
from backend.core.models import Tenant, TenantMember
from backend.core.models.module_definition import ModuleDefinition
from backend.core.models.tenant_module import TenantModule
from backend.extensions import db
from backend.modules.entities import Contatto, Indirizzo, Ruolo, Soggetto
from backend.modules.users.infrastructure.models import User


def init_db():
    print("Initializing database...")
    app = create_app()

    with app.app_context():
        print("Creating tables...")
        db.create_all()

        # Check if already seeded
        existing_tenant = Tenant.query.filter_by(slug='flaskerp-main').first()
        if existing_tenant:
            print(f"Database already seeded (tenant '{existing_tenant.slug}' found). Skipping.")
            return True

        owner = User.query.filter(User.role.in_(("owner", "admin"))).first()
        if not owner:
            print("No administrator found. Run: python -m backend.cli bootstrap")
            print("Skipping tenant and owner-dependent seed data.")
            return True

        # Create default tenant (ERP del owner)
        print("Creating default tenant...")
        tenant = Tenant(
            name='ERPSeed Main',
            slug='flaskerp-main',
            email=owner.email,
            plan='starter',
            is_active=True,
            max_users=5,
        )
        db.session.add(tenant)
        db.session.flush()

        # Assign owner to tenant
        owner.tenant_id = tenant.id

        # Add owner as member of tenant with admin role
        print("Adding owner to tenant...")
        member = TenantMember(
            tenant_id=tenant.id,
            userId=owner.id,
            ruolo='admin',
            stato='attivo',
            accepted_at=db.func.now()
        )
        db.session.add(member)

        # Create core modules
        print("Creating core modules...")

        # Core module (canonical catalog + tenant activation)
        core_module = ModuleDefinition.query.filter_by(module_id='core').first()
        if not core_module:
            core_module = ModuleDefinition(
                module_id='core',
                name='Core Entities',
                description='Entità core del sistema: Soggetto, Ruolo, Indirizzo, Contatto',
                category='core',
                version='1.0.0',
                is_free=True,
                price=None,
                plan_required='starter',
                dependencies=[],
                core_version_min='1.0.0',
                icon='box',
                menu_position=100,
                is_active=True,
            )
            db.session.add(core_module)
            db.session.flush()
        else:
            print("Core module already exists, reusing.")

        # Activate core module for the tenant
        activation = TenantModule.query.filter_by(
            tenant_id=tenant.id,
            module_id='core',
        ).first()
        if activation:
            activation.is_enabled = True
            activation.enabled_at = datetime.utcnow()
            activation.disabled_at = None
            activation.config = {}
        else:
            db.session.add(TenantModule(
                tenant_id=tenant.id,
                module_id='core',
                is_enabled=True,
                enabled_at=datetime.utcnow(),
                config={},
            ))

        # Create default roles for the tenant
        print("Creating default roles...")
        ruoli_default = [
            ('cliente', 'Cliente', 'Cliente finale'),
            ('fornitore', 'Fornitore', 'Fornitore di beni/servizi'),
            ('dipendente', 'Dipendente', 'Dipendente dell\'azienda'),
            ('autista', 'Autista', 'Autista per consegne'),
            ('consulente', 'Consulente', 'Consulente esterno'),
        ]

        for codice, nome, descrizione in ruoli_default:
            ruolo = Ruolo(
                codice=codice,
                nome=nome,
                descrizione=descrizione,
                is_active=True,
                tenant_id=tenant.id
            )
            db.session.add(ruolo)

        db.session.commit()

        print("\n" + "="*50)
        print("Database initialized successfully!")
        print("="*50)
        print(f"\nOwner User:")
        print(f"  Email: {owner.email}")
        print(f"\nDefault Tenant:")
        print(f"  Name: {tenant.name}")
        print(f"  Slug: {tenant.slug}")
        print(f"  Plan: {tenant.plan}")
        print("="*50)

        return True


if __name__ == "__main__":
    init_db()
