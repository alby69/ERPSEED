"""Reusable factories for API-level tests."""


def create_soggetto(
    client,
    auth_headers,
    tipo="persona_giuridica",
    nome=None,
    cognome=None,
    ragione_sociale=None,
):
    """Create a soggetto through the API and return its JSON payload."""
    payload = {
        "tipo_soggetto": tipo,
        "nome": nome or ("Dipendente" if tipo == "persona_fisica" else "Cliente"),
    }
    if tipo == "persona_fisica":
        payload.update(
            {
                "cognome": cognome or "Rossi",
                "codice_fiscale": "RSSMRA85M01H501Z",
            }
        )
    else:
        payload.update(
            {
                "ragione_sociale": ragione_sociale or "Cliente Test Srl",
                "codice_fiscale": "CLNTST85M01H501Z",
                "partita_iva": "01234567890",
            }
        )

    resp = client.post("/api/v1/soggetti", json=payload, headers=auth_headers)
    assert resp.status_code == 201, f"Soggetto creation failed: {resp.get_json()}"
    return resp.get_json()
