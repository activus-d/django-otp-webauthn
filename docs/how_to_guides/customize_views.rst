.. _customize-views:

Customize views
===============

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
        status_code = 403
        default_code = "passkey_registration_unavailable"
        # The end user sees this detail, so don't include technical or sensitive information.
        default_detail = "You can't register a new passkey right now."


    def your_function_that_does_something(user):
        # Placeholder: replace this with your own check.
        # Return True to stop the user from registering.
        return False


    class MyCustomBeginCredentialRegistrationView(BaseBeginCredentialRegistration):
        def check_can_register(self):
            user = self.get_user()

            # Perform some checks that may stop a user from registering
            # and raise an OTPWebAuthnApiError error
            if your_function_that_does_something(user):
                raise PasskeyRegistrationUnavailableError()

The registration views check that the user has verified with an existing MFA device before they call ``check_can_register()``. Overriding ``check_can_register()`` doesn't bypass this check, and a user who is enrolled in MFA but not verified gets a 403 ``user_not_verified`` error before your check runs. To change which users count as enrolled in MFA, override ``user_is_mfa_enrolled(user)`` on your view. By default, it returns ``True`` if the user has any confirmed django-otp device. For more information, see :ref:`views`.

Change who must verify before registering
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``BeginCredentialRegistrationView`` and ``CompleteCredentialRegistrationView`` each run the verification check. If you override ``user_is_mfa_enrolled(user)``, override it on both views and register both URLs. If you override it only on the begin view, the complete view still returns a 403 error.

.. code-block:: py

    from django.contrib.auth.models import AbstractBaseUser

    from django_otp_webauthn.views import (
        BeginCredentialRegistrationView as BaseBeginCredentialRegistration,
        CompleteCredentialRegistrationView as BaseCompleteCredentialRegistration,
    )


    class EnrollmentMixin:
        def user_is_mfa_enrolled(self, user: AbstractBaseUser) -> bool:
            # Return True when the user must verify before registering.
            # Replace this with your own rule.
            return super().user_is_mfa_enrolled(user)


    class MyCustomBeginCredentialRegistrationView(
        EnrollmentMixin, BaseBeginCredentialRegistration
    ):
        pass


    class MyCustomCompleteCredentialRegistrationView(
        EnrollmentMixin, BaseCompleteCredentialRegistration
    ):
        pass

.. warning::

    If ``user_is_mfa_enrolled`` returns ``False`` for a user who has a confirmed device, you remove the protection for that user. Someone who only has the user's password can then add a passkey without verifying with the existing device.

Register custom views
---------------------

To use your custom views, register their URLs in place of the URL patterns provided by Django OTP WebAuthn:

.. code-block:: py

    from django.urls import path, include
    from yourapp.views import (
        MyCustomBeginCredentialRegistrationView,
        MyCustomCompleteCredentialRegistrationView,
    )

    urlpatterns = [
        # Place your customized view *before*
        # the django_otp_webauthn.urls include
        path(
            "webauthn/registration/begin/",
            MyCustomBeginCredentialRegistrationView.as_view(),
            name="credential-registration-begin",
        ),
        # Register your complete view the same way if you customized it
        path(
            "webauthn/registration/complete/",
            MyCustomCompleteCredentialRegistrationView.as_view(),
            name="credential-registration-complete",
        ),
        path(
            "webauthn/",
            include("django_otp_webauthn.urls", namespace="otp_webauthn"),
        ),
    ]
