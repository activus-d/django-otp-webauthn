:og:title: Customize views in Django OTP WebAuthn
:og:description: Learn how to subclass and customize Django OTP WebAuthn views to modify passkey registration, authentication, and application-specific behavior.
:og:image:alt: Learn how to subclass and customize Django OTP WebAuthn views to modify passkey registration, authentication, and application-specific behavior.

.. meta::
    :title: Customize views in Django OTP WebAuthn
    :description: Learn how to subclass and customize Django OTP WebAuthn views to modify passkey registration, authentication, and application-specific behavior.

.. _customize-views:

How-to: customize views
=======================

Django OTP WebAuthn has four built-in views that manage registration and authentication. While these views provide default behavior, you can subclass them to meet specific requirements. For example, you can restrict registration based on custom conditions or add logging mechanisms during the authentication process.

Django OTP WebAuthn provides the following built-in views:

* ``BeginCredentialRegistrationView``

* ``CompleteCredentialRegistrationView``

* ``BeginCredentialAuthenticationView``

* ``CompleteCredentialAuthenticationView``

Create custom views
-------------------

To customize a view, subclass the relevant base class and override its methods. For more information, see the reference documentation on :ref:`Views <views>`.

For example, you can restrict :term:`passkey <passkey/discoverable credential>` registration by creating custom views in your ``views.py`` file like this:

.. code-block:: py

    from django_otp_webauthn.views import BeginCredentialRegistrationView as BaseBeginCredentialRegistration
    from django_otp_webauthn.exceptions import OTPWebAuthnApiError

    class PasskeyRegistrationUnavailableError(OTPWebAuthnApiError):
    	...

    class MyCustomBeginCredentialRegistrationView(BaseBeginCredentialRegistration):
    	def check_can_register(self):
            user = self.get_user()

        # Perform some checks that may stop a user from registering
        # and raise a OTPWebAuthnApiError error
    	if your_function_that_does_something(user)...:
            raise PasskeyRegistrationUnavailableError()

Register custom views
---------------------

To use your custom views, register their URLs in place of the URL patterns provided by Django OTP WebAuthn:

.. code-block:: py

    from django.urls import path, include
    from yourapp.views import MyCustomBeginCredentialRegistrationView

    urlpatterns = [
        # Place your customized view *before*
        # the django_otp_webauthn.urls include
        path(
            "webauthn/registration/begin/",
            MyCustomBeginCredentialRegistrationView.as_view(),
            name="credential-registration-begin",
        ),
        path(
            "webauthn/",
            include("django_otp_webauthn.urls", namespace="otp_webauthn"),
        ),
    ]

.. _limit-credentials-per-user:

Limit the number of passkeys per user
-------------------------------------

To cap how many passkeys a user can have, set ``OTP_WEBAUTHN_MAX_CREDENTIALS_PER_USER`` in your Django settings. You don't need a custom view for this. By default the setting is ``None``, which means there is no limit.

.. code-block:: py

    # settings.py
    OTP_WEBAUTHN_MAX_CREDENTIALS_PER_USER = 5

When the user already has at least that many credentials, the registration views refuse the request with an HTTP 403 response and the error code ``credential_limit_reached``. This applies to both the begin and the complete registration URLs. The default message is "You can't register any more Passkeys for this account."

Keep the following in mind:

* All passkeys of the user count, including unconfirmed (disabled) ones. Passkeys of other users don't count. Other MFA devices, such as TOTP devices, don't count either.

* A user who already has more passkeys than the limit is also refused. The limit only stops new registrations: the user keeps their existing passkeys and can still sign in with them.

* A limit of ``0`` refuses every registration.

* The limit is checked after the session verification check and before ``check_can_register()``. A user who has confirmed django_otp devices and an unverified session gets the ``user_not_verified`` error instead.

* The limit applies even if you override ``check_can_register()`` in a custom view. Your override doesn't bypass it.

The limit isn't tested against concurrent registrations, so don't rely on it as a strict guarantee when a user registers several passkeys at the same time.
