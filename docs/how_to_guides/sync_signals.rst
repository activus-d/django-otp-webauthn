.. _sync-signals:

Sync signals with the browser
=============================

Browsers keep their own record of the passkeys and user details for your site. When a user changes their name or you delete one of their credentials, the browser doesn't know about it. Django OTP WebAuthn can tell the browser about these changes using the ``PublicKeyCredential.signalCurrentUserDetails`` and ``PublicKeyCredential.signalAllAcceptedCredentials`` browser methods. The browser can then update the user details and hide removed credentials from future authentication prompts.

This feature is opt-in. Django OTP WebAuthn never requests a sync by itself. You have to call ``request_user_details_sync`` in your own code, for example after a user deletes a passkey or changes their name.

Add the template tag
--------------------

Load the ``otp_webauthn`` template tags and add ``{% render_otp_webauthn_sync_signals_scripts %}`` to a template that most pages of your site extend. For example, add it at the end of the ``<body>`` element of your base template:

.. code-block:: html+django

    {% load otp_webauthn %}<!DOCTYPE html>
    <html lang="en">
        <body>
            {% block content %}{% endblock content %}
            {% render_otp_webauthn_sync_signals_scripts %}
        </body>
    </html>

The tag needs ``request`` in the template context. Add ``django.template.context_processors.request`` to the context processors of your template engine, or pass ``request`` to your template yourself.

The tag renders nothing unless the user is authenticated and a sync was requested. When it does render, it outputs a ``json_script`` element with the ID ``otp_webauthn_sync_signals_config`` and an asynchronous module script, ``django_otp_webauthn/otp_webauthn_sync_signals.js``. The configuration contains the relying party ID, the user handle, the user name and display name, and the IDs of the user's credentials. The credentials include ones that aren't confirmed at the moment, but not those of other users. The script reads the configuration and then removes the ``json_script`` element from the page.

To use the tag in the Django admin, add it to the ``extrabody`` block of an ``admin/base.html`` template override:

.. code-block:: html+django

    {% extends "admin/base.html" %}
    {% load otp_webauthn %}

    {% block extrabody %}
        {{ block.super }}
        {% render_otp_webauthn_sync_signals_scripts %}
    {% endblock extrabody %}

Request a sync
--------------

Call ``django_otp_webauthn.utils.request_user_details_sync`` with the current request. It sets a flag in the user's session and saves the session. The scripts render on the next page that includes the template tag.

The following view lets a user delete one of their passkeys and then requests a sync. Replace ``"account"`` with the name of a URL in your project.

Deleting a passkey changes how a user can sign in, so the view must check more than a password login. A password login alone doesn't prove the user passed a second factor. The example uses the ``otp_required`` decorator from django-otp, which requires the user to be authenticated and verified by a registered OTP device. This needs ``django_otp.middleware.OTPMiddleware`` in your ``MIDDLEWARE`` setting. If your project uses a different access check, use that instead, but make sure it requires a verified second factor.

.. code-block:: py

    from django.http import HttpRequest, HttpResponse
    from django.shortcuts import get_object_or_404, redirect
    from django.views.decorators.http import require_POST
    from django_otp.decorators import otp_required
    from django_otp_webauthn.utils import (
        get_credential_model,
        request_user_details_sync,
    )

    WebAuthnCredential = get_credential_model()


    @otp_required
    @require_POST
    def delete_passkey(request: HttpRequest, pk: int) -> HttpResponse:
        credential = get_object_or_404(
            WebAuthnCredential, pk=pk, user=request.user
        )
        credential.delete()

        # The browser is told on the next page load that includes the tag
        request_user_details_sync(request)
        return redirect("account")

The flag is a single value in the session, so calling ``request_user_details_sync`` several times before the next page load that renders the tag leads to one sync attempt, not one per call. The template tag removes the flag when it renders, before the browser runs the script. If the browser then fails or doesn't support the methods, the flag is already gone and the sync isn't retried. To try again, call ``request_user_details_sync`` again.

Unsupported browsers
--------------------

If a browser doesn't provide ``PublicKeyCredential.signalCurrentUserDetails``, the script logs a warning to the browser console and stops. It then doesn't send either signal, including the accepted credentials signal. If the browser provides the first method but not ``PublicKeyCredential.signalAllAcceptedCredentials``, the script logs a warning and only sends the user details signal.

Check the documentation of the browsers you support to learn which of them provide these methods.

See also
--------

* :ref:`quickstart` for setting up Django OTP WebAuthn.

* :ref:`Models <models>` for ``credential_id_base64url`` and ``handle_base64url``.
