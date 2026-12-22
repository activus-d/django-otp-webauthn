.. _identify-authenticators:

Identify authenticators
=======================

Django OTP WebAuthn includes an optional app, ``django_otp_webauthn.contrib.identify``, that identifies the :term:`authenticator` that created a credential. It looks up the credential's AAGUID using the ``identify-passkey`` package. You can use the result to show a name and an icon, such as "Apple Passwords", next to each credential in the Django admin or in your own templates.

When the AAGUID doesn't match a known authenticator, the lookup returns ``None``.

.. warning::
   Use the result only to inform people, for example to label credentials. Don't use it to make security decisions, such as allowing or blocking a login or a credential. The AAGUID comes from the registration data that the client sends, and support for attestations isn't actively implemented (see :ref:`Models <models>`). The name and icon aren't proof of which authenticator created the credential.

Install the package
-------------------

Install Django OTP WebAuthn with the ``identify`` extra. This installs ``identify-passkey`` at version 1 or later, and earlier than version 2:

.. code-block:: console

    pip install "django-otp-webauthn[identify]"

Turn on the app
---------------

1. Add the app to ``INSTALLED_APPS``:

   .. code-block:: py

       INSTALLED_APPS = [
           # Your other apps
           "django_otp_webauthn",
           "django_otp_webauthn.contrib.identify",
       ]

2. Add ``PasskeyIconsFinder`` to ``STATICFILES_FINDERS``. The finder serves the icons from ``identify-passkey`` under the ``django_otp_webauthn/passkey-icons`` static file prefix. Keep Django's default finders in the list:

   .. code-block:: py

       STATICFILES_FINDERS = [
           "django.contrib.staticfiles.finders.FileSystemFinder",
           "django.contrib.staticfiles.finders.AppDirectoriesFinder",
           "django_otp_webauthn.contrib.identify.PasskeyIconsFinder",
       ]

Django runs the following system checks when the app is in ``INSTALLED_APPS``:

* ``otp_webauthn_identify.E001``: the ``identify-passkey`` package isn't installed.

* ``otp_webauthn_identify.E002``: ``PasskeyIconsFinder`` isn't in ``STATICFILES_FINDERS``. A subclass of ``PasskeyIconsFinder`` also satisfies this check.

Show names and icons in the admin
---------------------------------

The built-in ``WebAuthnCredentialAdmin`` class doesn't use the identify app. To show the authenticator in your own admin class, add the classes from ``django_otp_webauthn.contrib.identify.admin``:

* ``AuthenticatorThumbnailMixin`` adds the ``credential_icon_thumbnail`` column, which shows the icon. It shows nothing when the authenticator is unknown.

* ``AuthenticatorNameMixin`` adds the ``authenticator_name`` column, which shows the inferred name. It shows "Unknown Authenticator" when the authenticator is unknown.

.. code-block:: py

    from django.contrib import admin

    from django_otp_webauthn.contrib.identify.admin import (
        AuthenticatorNameMixin,
        AuthenticatorThumbnailMixin,
    )
    from django_otp_webauthn.utils import get_credential_model

    WebAuthnCredential = get_credential_model()


    @admin.register(WebAuthnCredential)
    class MyCredentialAdmin(
        AuthenticatorThumbnailMixin, AuthenticatorNameMixin, admin.ModelAdmin
    ):
        list_display = ["user", "credential_icon_thumbnail", "authenticator_name"]

``get_credential_model`` returns the model set in ``OTP_WEBAUTHN_CREDENTIAL_MODEL``, so the example also works with a custom credential model. The library doesn't register an admin class for you. You can also add these classes to a subclass of ``django_otp_webauthn.admin.WebAuthnCredentialAdmin``. That class sets ``list_display_links`` to ``["aaguid"]``, so if you replace ``list_display`` in the subclass, either keep ``"aaguid"`` in it or set your own ``list_display_links``. Otherwise Django's system check ``admin.E111`` fails.

Identify a credential in your code
----------------------------------

A credential model instance has an ``identify()`` method and an ``inferred_name`` property. For more information, see the reference documentation on :ref:`Models <models>`.

You can also call ``identify_passkey`` with an AAGUID:

.. code-block:: py

    from django_otp_webauthn.contrib.identify import identify_passkey


    def authenticator_name(aaguid: str) -> str | None:
        descriptor = identify_passkey(aaguid)
        if descriptor is None:
            return None
        return descriptor.name

``identify_passkey`` returns a ``PasskeyDescriptor`` or ``None``. A ``PasskeyDescriptor`` has the following attributes and methods:

* ``aaguid``: The AAGUID of the authenticator.

* ``name``: A human-readable name for the authenticator.

* ``icon_light`` and ``icon_dark``: A ``PasskeyIcon`` for light and dark themes, or ``None``. The same icon may be used for both themes.

* ``has_icon``: ``True`` if at least one icon is available.

* ``icon_data_uri(theme)``: A ``data:`` string for the ``"light"`` or ``"dark"`` icon. It returns ``None`` if that icon isn't available, and raises ``ValueError`` for any other theme.

* ``picture_html(img_attrs, picture_attrs)``: An HTML ``<picture>`` tag that follows the visitor's ``prefers-color-scheme``. It returns an empty string if no icon is available.

A ``PasskeyIcon`` has the ``static_url``, ``mime_type``, ``theme``, and ``data_uri`` properties.

Use the icon in a template
--------------------------

Call ``picture_html`` from a view or template tag to get the HTML for an icon. It returns a ``SafeString``, so Django doesn't escape it again when you render it in a template. By default, the ``<img>`` tag gets ``width="32"`` and an ``alt`` attribute set to the authenticator's name. Attributes you pass replace these defaults:

.. code-block:: py

    from django_otp_webauthn.contrib.identify import identify_passkey


    def passkey_icon_html(credential):
        descriptor = identify_passkey(credential.aaguid)
        if descriptor is None:
            return ""
        return descriptor.picture_html(
            img_attrs={"width": "48", "class": "passkey-icon"},
            picture_attrs={"class": "passkey-picture"},
        )

.. warning::
   ``picture_html`` passes the attributes through ``django.forms.utils.flatatt``, which assumes the attribute names are already escaped. Don't pass data that users control, such as a credential name that a user typed, without escaping it first.
