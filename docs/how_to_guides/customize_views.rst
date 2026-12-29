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

.. _limit-passkeys-per-user:

Limit Passkeys per user
-----------------------

To cap how many Passkeys a user may register, use the built-in
:django_otp_webauthn:setting:`OTP_WEBAUTHN_MAX_CREDENTIALS_PER_USER` setting
instead of writing a custom view. Set it in your ``<project>/settings.py`` file:

.. code-block:: py

    # settings.py
    OTP_WEBAUTHN_MAX_CREDENTIALS_PER_USER = 5

When the setting is set, the built-in registration views refuse a new
registration with HTTP 403 and error code ``credential_limit_reached`` once the
logged-in user has reached the limit. The default value is ``None``, which
applies no limit, and a value of ``0`` refuses every new registration. For the
counting rules and the error response, see
:ref:`registration-credential-limit`.

The views read the setting on every registration request. Django loads settings
from your settings file at startup, and the Django documentation states that the
only place you should assign to settings is in a settings file. Restart the
application after you change this value.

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

The built-in checks run before ``check_can_register`` and separately from it, so
overriding ``check_can_register`` doesn't skip them. For a registration request,
the views check in this order: the user is authenticated, an MFA-enrolled user is
verified, the per-user credential limit, and then ``check_can_register``. An
unverified user with confirmed django_otp devices therefore receives the
``user_not_verified`` error, not ``credential_limit_reached``. The built-in
credential limit is described in :ref:`limit-passkeys-per-user`.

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
