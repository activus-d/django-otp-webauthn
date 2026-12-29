:og:title: Django OTP WebAuthn views reference
:og:description: Reference for Django OTP WebAuthn views used for passkey registration, authentication, verification, and WebAuthn-related endpoints.
:og:image:alt: Reference for Django OTP WebAuthn views used for passkey registration, authentication, verification, and WebAuthn-related endpoints.

.. meta::
    :title: Django OTP WebAuthn views reference
    :description: Reference for Django OTP WebAuthn views used for passkey registration, authentication, verification, and WebAuthn-related endpoints.

.. _views:

Reference: views
================

Django OTP WebAuthn provides the following built-in API views:

BeginCredentialRegistrationView
-------------------------------

``BeginCredentialRegistrationView`` is responsible for sending the challenge and
options for credential registration back to the client. It also sets up the state
in the session and requires the user to be logged in.

When the logged-in user has reached the per-user credential limit, the view
returns HTTP 403 with error code ``credential_limit_reached``. For details, see
:ref:`registration-credential-limit`.

CompleteCredentialRegistrationView
----------------------------------

``CompleteCredentialRegistrationView`` receives data from the client about the
created credential, validates it, and stores it in the database.

If validation fails, it returns an error response to notify the frontend that the
registration was unsuccessful. The frontend then informs the browser that the
registration was unsuccessful, prompting the removal of the partially registered
:term:`passkey <passkey/discoverable credential>`.

When the logged-in user has reached the per-user credential limit, the view
returns HTTP 403 with error code ``credential_limit_reached`` instead of storing
the credential. For details, see :ref:`registration-credential-limit`.

.. _registration-credential-limit:

Per-user credential limit
-------------------------

The :django_otp_webauthn:setting:`OTP_WEBAUTHN_MAX_CREDENTIALS_PER_USER` setting
caps how many Passkeys one user may register. The limit applies to
``BeginCredentialRegistrationView`` and ``CompleteCredentialRegistrationView``,
which both check it for the logged-in user on every request. When the setting is
``None``, which is the default, no limit is applied.

Only the Passkeys of the logged-in user are counted. Credentials belonging to
other users don't count, and credentials that are not confirmed count as well.
When the number of Passkeys is equal to or greater than the limit, the view
refuses the registration with HTTP 403 and this JSON body:

.. code-block:: json

    {
        "detail": "You can't register any more Passkeys for this account.",
        "code": "credential_limit_reached"
    }

The message in ``detail`` is translated, so it can appear in another language.
The ``code`` value is always ``credential_limit_reached``. The error is raised as
``django_otp_webauthn.exceptions.CredentialLimitReached``.

A limit of ``0`` refuses every new registration. Lowering the limit doesn't remove
or disable Passkeys that a user has already registered, and the setting doesn't
affect authentication.

The credential limit check runs after the check that an MFA-enrolled user has
verified their identity, so an unverified user with confirmed django_otp devices
receives the ``user_not_verified`` error instead.

BeginCredentialAuthenticationView
---------------------------------

``BeginCredentialAuthenticationView`` is responsible for sending the challenge
and options to use during authentication back to the client. It also sets up the
state in the session.

If the user is already logged in, such as during 2FA verification, then it sets the
``allowCredentials`` option. This ensures that the browser prompt shows only the
end-user credentials registered to the logged-in user.

CompleteCredentialAuthenticationView
------------------------------------

``CompleteCredentialAuthenticationView`` receives data from the client after the
user approves the login prompt. It then looks up the correct ``WebAuthnCredential``
object in the database using the received ``credential_id``. The signature is
validated using the :term:`public key` stored on the WebAuthnCredential instance.

The system also checks other requirements, such as whether the :term:`authenticator`
performed user verification by prompting for a PIN, password, or fingerprint,
if requested.

Finally, the system logs in the user associated with the ``WebAuthnCredential``
and marks them as having passed 2FA authentication.

.. _wellknownwebauthnview:

WellKnownWebAuthnView
---------------------

``WellKnownWebAuthnView`` supports :term:`WebAuthn` across related origins. The
view permits public access, doesn't require authentication, and accepts only
``GET`` requests. It also accepts origins that use ``https`` or ``http://localhost``
for local development, and caches successful responses for one hour.

When no related origins are configured, the view returns HTTP 404 with error code
``related_origins_not_configured``. For details, see
:ref:`related-origins-not-configured`.

Use cases
~~~~~~~~~

Two use cases necessitate allowing requests from related origins.

The first use case is deployments that use different
:term:`country code top-level domains (ccTLD) <country code top-level domain (ccTLD)>`
worldwide. For example, a grocery website might use ``https://grocery.com``
for users in the United States, ``https://grocery.co.uk``
for the United Kingdom, and ``https://grocery.de`` for Germany.

The second use case is for organizations that offer additional services with
different or extended branding and share the same accounts. For example, a
grocery website may have a website for taking orders from buyers and a separate
website for tracking delivery.

How it works
~~~~~~~~~~~~

``WellKnownWebAuthnView`` works by allowing a :term:`relying party` to provide a
list of valid origins for a given :term:`relying party ID (rpID)`.

During a WebAuthn operation, the browser checks whether the current origin matches
the rpID. If the origin and rpID differ, and the browser supports related origin
requests, then the browser queries the ``/.well-known/webauthn`` endpoint hosted at the
rpID. The server responds with a JSON document that includes a top-level
``origins`` key, with a list of related origins as its value. The browser
verifies the list and continues with authentication if the current origin is included.

The browser processes this list using **labels**. A label refers to the part of
the domain directly preceding the top-level domain. For example, ``grocery`` is
the label for domains like ``https://grocery.com``, ``https://grocery.co.uk``,
and ``https://grocery.de``. This grouping allows browsers to efficiently support origin lists
without processing excessive unique entries.

Client implementations shouldn't support more than five labels. If the list
contains 30 domains that all share the label ``grocery``, then the browser counts
these as a single unique label.

Configuration
~~~~~~~~~~~~~

To support related origins, define the list of allowed origins in the
:django_otp_webauthn:setting:`OTP_WEBAUTHN_RP_RELATED_ORIGINS` setting.
Each origin must use ``https``, except for ``http://localhost`` during development.

Also, a JSON document must be hosted at the WebAuthn well-known path for the rpID,
``/.well-known/webauthn``. For example, if the rpID is ``grocery.com``, then the full
URL would be ``https://grocery.com/.well-known/webauthn``. The server must also
respond with a content type of ``application/json``. The JSON response must
contain the list of related origins configured in
:django_otp_webauthn:setting:`OTP_WEBAUTHN_RP_RELATED_ORIGINS` in the
``<project>/settings.py`` file.

Here is an example configuration in the ``<project>/settings.py`` file:

.. code-block:: py

    OTP_WEBAUTHN_RP_RELATED_ORIGINS = [
        "https://grocery.com",
        "https://grocery.co.uk",
        "https://grocery.de",
    ]

The JSON response will look like this:

.. code-block:: json

    {
        "origins": [
            "https://grocery.com",
            "https://grocery.co.uk",
            "https://grocery.de",
        ]
    }

.. _related-origins-not-configured:

Related origins not configured
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

:django_otp_webauthn:setting:`OTP_WEBAUTHN_RP_RELATED_ORIGINS` is an empty list by
default. While it is empty, the view refuses the request with HTTP 404 and this
JSON body:

.. code-block:: json

    {
        "detail": "No related origins are configured.",
        "code": "related_origins_not_configured"
    }

The message in ``detail`` is translated, so it can appear in another language.
The ``code`` value is always ``related_origins_not_configured``. The error is
raised as ``django_otp_webauthn.exceptions.RelatedOriginsNotConfigured``.

The view checks the return value of ``get_related_origins()``, which returns
:django_otp_webauthn:setting:`OTP_WEBAUTHN_RP_RELATED_ORIGINS` by default. A
subclass that overrides ``get_related_origins()`` and returns at least one origin
serves that list with HTTP 200, even when the setting is empty.

A successful response carries a ``Cache-Control`` header with ``public`` and
``max-age=3600``, which allows HTTP caches to reuse it for one hour. The 404
response has no ``Cache-Control`` header. The view reads the setting for every
request, but Django loads settings from your settings file at startup, so restart
your application after you change the value.

The 404 doesn't remove or change the Passkeys that users already registered.

Choosing rpID
~~~~~~~~~~~~~

The most important decision when configuring your application for related origins
is choosing a primary rpID. All related origins must use the primary rpID for
authentication. You should select the domain most closely tied to your brand,
usually the ``.com`` domain.

Existing deployments that already use multiple rpIDs face different challenges.
The system must maintain backward compatibility while implementing the related
origins feature. Users with passkeys tied to the local rpID can continue normal
operations, while those with credentials from other origins require additional
steps. The solution requires each existing rpID to serve its well-known WebAuthn
document listing all authorized origins. The backend must track which rpID created
each passkey through explicit metadata or derived information. The login interface
must handle cases where automatic recognition fails by implementing username-based
lookup flows that redirect users to the correct authentication endpoint.

Browser compatibility
~~~~~~~~~~~~~~~~~~~~~

All deployments must account for browser compatibility since not all browsers
support related origin requests. The system should detect browser capabilities
and provide fallback authentication methods when needed. For the list of
supported browsers, see `Matrix <https://passkeys.dev/device-support/#matrix>`_.
