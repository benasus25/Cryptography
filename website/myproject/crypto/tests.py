import os
import tempfile

from django.test import Client, TestCase, override_settings

CIPHERS = ['reverse', 'caesar', 'transposition', 'vignere', 'multiplicative', 'substitution', 'otp']


class VisitorTests(TestCase):

	def encrypt(self, visitor, message, algo):
		visitor.post('/encrypt/', {'message': message, 'algo': algo})
		return visitor.get('/encrypted/').context['encrypted_message']

	def decrypt(self, visitor, message, algo):
		visitor.post('/decrypt/', {'message': message, 'algo': algo})
		return visitor.get('/decrypted/').context['decrypted_message'].rstrip()

	def test_two_visitors_only_see_their_own_messages(self):
		for algo in CIPHERS:
			with self.subTest(algo=algo):
				asha, ben = Client(), Client()
				asha_text = self.encrypt(asha, 'Hello from Asha', algo)
				ben_text = self.encrypt(ben, 'Ben was here too', algo)

				page = asha.get('/encrypted/')
				self.assertContains(page, 'Hello from Asha')
				self.assertNotContains(page, 'Ben was here too')

				self.assertEqual(self.decrypt(asha, asha_text, algo), 'Hello from Asha')
				self.assertEqual(self.decrypt(ben, ben_text, algo), 'Ben was here too')
				self.assertNotContains(asha.get('/decrypted/'), 'Ben was here too')

	def test_new_visitor_sees_nothing(self):
		self.encrypt(Client(), 'Private note', 'caesar')
		visitor = Client()
		self.assertRedirects(visitor.get('/encrypted/'), '/encrypt/')
		self.assertRedirects(visitor.get('/decrypted/'), '/decrypt/')

	def test_random_keys_are_not_shared(self):
		for algo in ('substitution', 'otp'):
			with self.subTest(algo=algo):
				text = self.encrypt(Client(), 'Private note', algo)
				response = Client().post('/decrypt/', {'message': text, 'algo': algo})
				self.assertContains(response, 'This browser has no key')

	def test_other_ciphers_can_be_decrypted_by_the_receiver(self):
		for algo in ('reverse', 'caesar', 'transposition', 'vignere', 'multiplicative'):
			with self.subTest(algo=algo):
				text = self.encrypt(Client(), 'Meet at noon', algo)
				self.assertEqual(self.decrypt(Client(), text, algo), 'Meet at noon')

	def test_shared_files_are_only_written_in_debug_mode(self):
		with tempfile.TemporaryDirectory() as folder:
			os.makedirs(folder + '/data')
			os.makedirs(folder + '/site')
			before = os.getcwd()
			os.chdir(folder + '/site')
			try:
				self.encrypt(Client(), 'Private note', 'otp')
				self.assertEqual(os.listdir('../data'), [])
				with override_settings(DEBUG=True):
					self.encrypt(Client(), 'Private note', 'otp')
				self.assertEqual(sorted(os.listdir('../data')), ['key.txt', 'otp.txt'])
			finally:
				os.chdir(before)
