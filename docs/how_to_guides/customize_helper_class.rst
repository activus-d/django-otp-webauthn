.. _customize-helper-class:

Customize helper class
======================

The :term:`WebAuthn` helper class acts as the bridge between views, models, and ``py_webauthn``. You can customize it to customize the behavior of WebAuthn in your Django application. For example, if you add additional fields to the credential model, you may want to override the ``create_credential`` method to populate these fields.

To customize the WebAuthn helper class, follow these steps:

1. Start by subclassing ``django_otp_webauthn.helpers.WebAuthnHelper`` and override its methods as needed to implement your custom logic. For example, you can override the ``create_credential`` method by creating a ``webauthn_helpers.py`` file in your Django app:

.. code-block:: py

    from django_otp_webauthn.helpers import WebAuthnHelper

    class CustomWebAuthnHelper(WebAuthnHelper):
        def create_credential(self, *args, **kwargs):
            # Override methods here
            credential = super().create_credential(*args, **kwargs)
            credential.my_custom_field = "my_custom_value"

            # The caller is responsible for saving the credential
            return credential

2. Replace the default helper class with your custom class by updating the ``OTP_WEBAUTHN_HELPER_CLASS`` setting in your Django settings file. Set it to the dotted path of your custom class:

.. code-block:: py

    OTP_WEBAUTHN_HELPER_CLASS = "<your-app>.webauthn_helpers.CustomWebAuthnHelper"

.. _attestation-conveyance-preference:

Set the attestation conveyance preference
-----------------------------------------

The ``OTP_WEBAUTHN_ATTESTATION_CONVEYANCE_PREFERENCE`` setting tells the browser whether you want to receive :term:`attestation` information from the :term:`authenticator` when a user registers a credential. You don't need to subclass the helper class to change it. The ``get_attestation_conveyance_preference`` method of the helper returns the value of this setting.

The allowed values are ``"direct"``, ``"indirect"``, ``"enterprise"``, and ``"none"``. The default is ``"none"``.

.. code-block:: py

    OTP_WEBAUTHN_ATTESTATION_CONVEYANCE_PREFERENCE = "none"

If you set the value to ``"direct"`` or ``"indirect"``, the browser may ask the user to allow the website to read the make and model of their device. The user can reject the request. In that case, registration still succeeds, but no attestation information is available to you.

Django OTP WebAuthn includes the preference in the registration options it sends to the browser. For the current state of attestation support, see the :ref:`models` reference. For more information about the values, see the `WebAuthn specification <https://www.w3.org/TR/webauthn-3/#enumdef-attestationconveyancepreference>`_.

If the setting has any other value, the ``otp_webauthn.E070`` system check reports an error. Its hint lists the valid values.

Customize more options
----------------------

For further customization, modify the WebAuthn configuration options passed to the browser. For more information, see the reference docs on :ref:`Helper <helper>`.
