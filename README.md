# Cryptography

This project implements seven classical ciphers in Python and puts them behind a small Django website, where you can encrypt a message, decrypt it again and email the result.

It is for learning how these ciphers work. None of them is safe for protecting real secrets.

## Ciphers

| Cipher | How it works here |
| --- | --- |
| Reverse | Writes the message backwards |
| Caesar | Shifts each letter by 5 |
| Transposition | Writes the message into columns under the key `HACK` and reads them in alphabetical order |
| Vigenère | Shifts each letter by the matching letter of the key `lambo` |
| Multiplicative | Multiplies each letter's position by 5, modulo 26 |
| Substitution | Swaps each letter using a random alphabet |
| One-time pad (OTP) | Shifts each letter by its own number from a random list |

Every cipher except reverse and transposition writes a space as a full stop and turns it back when decrypting. Those ciphers work on the letters A to Z only, so numbers and punctuation don't survive.

## Getting started

You need Python 3 and Django. The site was created with Django 3.1.2, and it also runs on Django 6.1. There is no `requirements.txt`.

```bash
git clone https://github.com/benasus25/Cryptography.git
cd Cryptography/website/myproject
pip install django
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Paste the printed value into `.env` as `DJANGO_SECRET_KEY`, then start the site:

```bash
python manage.py runserver
```

Then open <http://localhost:8000>. Start the server from `website/myproject`, because it saves its output to `../data`.

You only need `python manage.py migrate` if you want to use the Django admin at `/admin/`.

## Configuration

Settings are read from the environment or from `website/myproject/.env`. Git ignores `.env`, so keep your real values there and never in the code.

| Variable | What it does | Default |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Django's signing key. The site doesn't start without it. | None, required |
| `DJANGO_DEBUG` | `True` turns on debug mode, for local development only | `False` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names the site answers to | `localhost,127.0.0.1` |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | Gmail account that sends encrypted messages | Empty |

To send email, also set `email_from` in `crypto/views.py` to your own address.

## Using the website

1. Choose **Send an encrypted message**, type a message, pick a cipher and press **Encrypt**.
2. The next page shows the encrypted text. Enter an address there to email it.
3. To read a message, go back to the home page, choose the decrypt button, paste the text and pick the same cipher.

The site keeps only the last key, in memory. Decrypt a transposition, Vigenère, substitution or OTP message before you encrypt another one or restart the server.

## Decrypting from the command line

Each time you encrypt, the site saves the text to `website/data/<cipher>.txt`, and the key to `website/data/key.txt` when the cipher has one. This script decrypts what it finds there:

```bash
cd crypto-algorithms
python decrypt.py
```

It prints each message and then **deletes the files it read**. `key.txt` holds only the latest key, so decrypt one message at a time.

## Project structure

```text
crypto-algorithms/            The ciphers, a template for new ones and decrypt.py
website/myproject/            The Django project
  algorithms/                 The website's copy of the ciphers
  crypto/                     Views for encrypting, decrypting and sending email
  templates/, static/         Pages and styles
website/data/                 Saved messages and the latest key
```

## Known issues

- The site stores the current message and key in variables that all visitors share, so one person can see another's message. Use it locally, by yourself.
- When you decrypt a transposition message, the site always returns the last message it encrypted and ignores the text you paste.
- Opening `/encrypted/` or `/decrypted/` before you have encrypted or decrypted something gives a server error.
- There are no automated tests.
