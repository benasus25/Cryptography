from django.shortcuts import render, redirect
from algorithms.reverse import ReverseCipher, ReverseCipherDecrypt
from algorithms.caesar import CaesarCipher, CaesarCipherDecrypt
from algorithms.transposition import TranspositionCipher
from algorithms.vignere import VignereCipher
from algorithms.multiplicative import MultiplicativeCipher
from algorithms.otp import OTP
from algorithms.substitution import SubstitutionCipher
from django.conf import settings
from django.core.mail import send_mail


# Vigenere uses the same key for everyone.
VIGNERE_KEY = 'lambo'

# Each visitor's messages and key live in their own session. Never keep them in
# module variables or shared files, because every visitor would share those.


def save_for_command_line(algo, encrypted_message, key):
	# crypto-algorithms/decrypt.py reads these files. All visitors share them, so
	# they are only written in debug mode, when you run the site for yourself.
	with open("../data/"+algo+".txt", "w") as file1:
		file1.write(encrypted_message)
	if key is not None:
		with open("../data/key.txt", "w") as file2:
			file2.write(str(key))


def home(request):
	return render(request, 'home.html')

def encrypted(request):
	if 'encrypted_message' not in request.session:
		return redirect('encrypt')

	encrypted_message = request.session['encrypted_message']
	algo = request.session['algo']
	context = {}
	context['encrypted_message'] = encrypted_message
	context['algo'] = algo
	context['message']= request.session['message']
	if request.method == 'POST':
		subject = 'text alert'
		email_from = 'sparshsinha.spavis@gmail.com'
		email = request.POST['email']
		message_to_be_sent ='Encrypted message: ' + encrypted_message + '\nalgo: {}'.format(algo)
		send_mail(subject, message_to_be_sent, email_from, [email])
	return render(request, 'encrypted.html', context)

def encrypt(request):
	if request.method == 'POST':
		message = request.POST['message']
		algo = request.POST['algo']
		encrypted_message = ''
		key = None
		
		if algo == 'reverse':
			reverse_algo = ReverseCipher(message)
			reverse_algo.encrypt()
			encrypted_message = reverse_algo.encrypted_message
		
		elif algo == 'caesar':
			caesar_cipher = CaesarCipher(message)
			caesar_cipher.encrypt(5)
			encrypted_message = caesar_cipher.encrypted_message

		elif algo == 'transposition':
			transposition_cipher = TranspositionCipher(message)
			encrypted_message, key = transposition_cipher.encrypt()
		
		elif algo == 'vignere':
			key = VIGNERE_KEY
			vignere = VignereCipher(message, key)
			encrypted_message = vignere.encrypt()
		
		elif algo == 'substitution':
			sub = SubstitutionCipher(message)
			encrypted_message = sub.encrypt()
			key = sub.key
			request.session['substitution_key'] = key

		elif algo == 'multiplicative':
			multi = MultiplicativeCipher(message)
			encrypted_message = multi.encrypt()

		elif algo == 'otp':
			otp = OTP(message)
			encrypted_message = otp.encrypt()
			key = otp.key
			request.session['otp_key'] = key

		else:
			return redirect('encrypt')

		request.session['message'] = message
		request.session['algo'] = algo
		request.session['encrypted_message'] = encrypted_message

		if settings.DEBUG:
			save_for_command_line(algo, encrypted_message, key)

		return redirect('encrypted')
	
	return render(request, 'encrypt.html')

def decrypt(request):
	if request.method == 'POST':
		message_X = request.POST['message']
		algo = request.POST['algo']
		
		if algo == 'reverse':
			reverse_decrypt = ReverseCipherDecrypt(message_X)
			decrypted_message = reverse_decrypt.decrypt()
		
		elif algo == 'caesar':
			caesar_decrypt = CaesarCipherDecrypt(message_X)			
			decrypted_message = caesar_decrypt.decrypt(5)
		
		elif algo == 'transposition':
			transposition_cipher = TranspositionCipher('')
			d = transposition_cipher.columns(message_X)
			decrypted_message = transposition_cipher.decrypt(d, message_X)

		elif algo == 'vignere':
			vignere = VignereCipher(' ', VIGNERE_KEY)
			decrypted_message = vignere.decrypt(message_X)

		elif algo == 'multiplicative':
			multi = MultiplicativeCipher(' ')
			decrypted_message = multi.decrypt(message_X)

		elif algo in ('substitution', 'otp'):
			# These keys are random, so only the visitor who encrypted has them.
			key = request.session.get(algo + '_key')
			if key is None or (algo == 'otp' and len(message_X) > len(key)):
				context = {'error': 'This browser has no key for that message. Decrypt it in the browser that encrypted it, before you encrypt another one with the same cipher.'}
				return render(request, 'decrypt.html', context)

			if algo == 'substitution':
				sub = SubstitutionCipher(' ', key)
				decrypted_message = sub.decrypt(message_X)
			else:
				otp = OTP(' ')
				decrypted_message = otp.decrypt(message_X, key)

		else:
			return redirect('decrypt')

		request.session['decrypted_message'] = decrypted_message
		return redirect('decrypted')
	return render(request, 'decrypt.html')

def decrypted(request):
	if 'decrypted_message' not in request.session:
		return redirect('decrypt')

	context = {}
	context['decrypted_message'] = request.session['decrypted_message']
	return render(request, 'decrypted.html', context)
