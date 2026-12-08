from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient, APIRequestFactory
from rest_framework_simplejwt.authentication import JWTAuthentication

User = get_user_model()


class AuthenticationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.details = {'name': 'Alex Smith', 'email': 'Alex@example.com', 'password': 'SensiblePass!891'}

    def test_register_and_login(self):
        response = self.client.post('/api/auth/register/', self.details, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['email'], 'alex@example.com')
        self.assertNotIn('password', response.data)
        user = User.objects.get(username='alex@example.com')
        self.assertTrue(user.check_password(self.details['password']))
        self.assertNotEqual(user.password, self.details['password'])

        response = self.client.post('/api/auth/login/', {
            'email': 'ALEX@example.com', 'password': self.details['password'],
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('refresh', response.data)
        request = APIRequestFactory().get('/', HTTP_AUTHORIZATION='Bearer ' + response.data['access'])
        authenticated_user, _ = JWTAuthentication().authenticate(request)
        self.assertEqual(authenticated_user, user)

    def test_registration_validation(self):
        self.client.post('/api/auth/register/', self.details, format='json')
        duplicate = self.client.post('/api/auth/register/', self.details, format='json')
        self.assertEqual(duplicate.status_code, 400)
        self.assertIn('email', duplicate.data)
        invalid = self.client.post('/api/auth/register/', {
            'name': 'Alex', 'email': 'invalid', 'password': '123',
        }, format='json')
        self.assertEqual(invalid.status_code, 400)
        weak = self.client.post('/api/auth/register/', {
            'name': 'Alex', 'email': 'other@example.com', 'password': '123',
        }, format='json')
        self.assertIn('password', weak.data)

    def test_invalid_login(self):
        self.client.post('/api/auth/register/', self.details, format='json')
        response = self.client.post('/api/auth/login/', {
            'email': self.details['email'], 'password': 'wrong-password',
        }, format='json')
        self.assertEqual(response.status_code, 401)
