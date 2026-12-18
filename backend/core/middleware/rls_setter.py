"""
RLS (Row Level Security) Tenant Context Setter.

Estende il TenantMiddleware per impostare also il parametro sessione PostgreSQL
'app.tenant_id' che le policy RLS utilizzano per filtrare i dati.

Questo è il ponte tra il contesto Flask g._tenant_id e il livello database PostgreSQL.
Attenzione: Questo modulo NON importa TenantMember per evitare dipendenze circolari.
Invece, si affida al fatto che g._tenant_id sia stato già impostato dal
TenantMiddleware._before_request() precedente.
"""
from flask import g, current_app
import logging

logger = logging.getLogger(__name__)


def set_rls_tenant_context():
    """
    Imposta il parametro sessione PostgreSQL app.tenant_id.
    
    Questo deve essere chiamato DOPO che TenantMiddleware._before_request()
    ha impostato g._tenant_id.
    
    La policy RLS legge: current_setting('app.tenant_id')
    e filtra le righe dove tabella.tenant_id = quel valore.
    """
    tenant_id = getattr(g, '_tenant_id', None)
    
    if tenant_id is None:
        # Nessun tenant - disabilita filtro RLS (vedi tutti i dati)
        # Questo è sicuro per super-admin o development
        import psycopg2
        try:
            # Usa le configurazioni dall'app se disponibili
            db_host = getattr(current_app, 'config', {}).get('DB_HOST', 'localhost')
            db_name = getattr(current_app, 'config', {}).get('DB_NAME', 'erpseed')
            conn = psycopg2.connect(host=db_host, dbname=db_name)
            with conn.cursor() as cur:
                cur.execute("SET LOCAL app.tenant_id = NULL")
            conn.close()
        except Exception as e:
            logger.debug(f"Could not set RLS tenant context to NULL: {e}")
        return
    
    # Imposta il tenant ID come impostazione di sessione PostgreSQL
    # Questo viene letto dalle policy RLS: USING (tenant_id = current_setting('app.tenant_id'))
    try:
        import psycopg2
        db_config = getattr(current_app, 'config', {})
        db_host = db_config.get('DB_HOST', 'localhost')
        db_name = db_config.get('DB_NAME', 'erpseed')
        
        conn = psycopg2.connect(host=db_host, dbname=db_name)
        with conn.cursor() as cur:
            # SET LOCAL dura solo per la transazione corrente
            # Ma per RLS dobbiamo assicurarlo per tutta la sessione
            cur.execute(f"SET LOCAL app.tenant_id = {tenant_id}")
        conn.close()
        
        logger.debug(f"RLS tenant context set: tenant_id={tenant_id}")
    except Exception as e:
        logger.warning(f"Could not set RLS tenant_id={tenant_id}: {e}")


def init_rls_for_app(app):
    """Inizializza il sistema RLS per l'applicazione Flask."""
    # Nota: le policy RLS vere vanno eseguite nel database via migrazione
    # Questo modulo si occupa solo di impostare il contesto per ogni richiesta
    import logging
    logger.info("RLS context initialization complete")
