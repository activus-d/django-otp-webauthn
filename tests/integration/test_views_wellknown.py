import pytest

from django_otp_webauthn.views import WellKnownWebAuthnView


@pytest.mark.django_db
def test_wellknown_webauthn__origins(client, settings):
    settings.OTP_WEBAUTHN_RP_RELATED_ORIGINS = ["https://example.com"]
    """Verify that the well-known endpoint returns the allowed origins."""
    response = client.get("/.well-known/webauthn")
    assert response.status_code == 200

    assert response["Content-Type"] == "application/json"
    data = response.json()
    assert "origins" in data
    assert data["origins"] == ["https://example.com"]
    assert "Cache-Control" in response
    assert "public" in response["Cache-Control"]
    assert "max-age=3600" in response["Cache-Control"]


@pytest.mark.django_db
def test_wellknown_webauthn__no_related_origins(client, settings):
    """Verify that the endpoint returns an uncached 404 if there are no related origins."""
    settings.OTP_WEBAUTHN_RP_RELATED_ORIGINS = []
    response = client.get("/.well-known/webauthn")
    assert response.status_code == 404
    assert response.json() == {
        "detail": "No related origins are configured.",
        "code": "related_origins_not_configured",
    }
    assert "Cache-Control" not in response


def test_wellknown_webauthn__custom_related_origins(rf, settings):
    """Verify that origins from an overridden ``get_related_origins`` are used."""
    settings.OTP_WEBAUTHN_RP_RELATED_ORIGINS = []

    class CustomView(WellKnownWebAuthnView):
        def get_related_origins(self):
            return ["https://example.org"]

    response = CustomView.as_view()(rf.get("/.well-known/webauthn"))
    assert response.status_code == 200
    assert b"https://example.org" in response.content
