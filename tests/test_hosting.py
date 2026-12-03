from pathlib import Path
import json
import os
import re
import tempfile
import unittest
from unittest.mock import patch

from werkzeug.security import generate_password_hash

from app import create_app
from services.contacts import save_contact, update_contact
from services.profile import load_profile, save_profile


class HostingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.password_hash = generate_password_hash('test-only-workspace-password')

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.config = {'TESTING':True,'HOSTED':True,'SECRET_KEY':'test-only-session-secret',
                       'WORKSPACE_PASSWORD_HASH':self.password_hash,'DATA_DIR':self.root,
                       'PROFILE_PATH':self.root/'profile.json','CONTACTS_PATH':self.root/'contacts.sqlite3',
                       'OPENAI_API_KEY':'test-not-a-real-key','LIVE_SEARCH_DAILY_LIMIT':2}
        self.app = create_app(self.config)
        profile, _ = load_profile(self.config['PROFILE_PATH'])
        save_profile(self.config['PROFILE_PATH'],dict(profile,display_name='Private owner profile'))
        self.live = {'title':'Private owner contact','url':'https://www.linkedin.com/in/private-owner-test',
                     'summary':'Test only. Finance in Dallas.','mode':'live'}
        contact, _ = save_contact(self.config['CONTACTS_PATH'],self.live)
        update_contact(self.config['CONTACTS_PATH'],contact['id'],{'notes':'Private owner notes'})
        self.filters = {'careers':['finance','analytics'],'location':'dallas','mode':'live','cmu_only':False}

    def get(self,client,path):
        return client.get(path,base_url='https://localhost')

    def post(self,client,path,**kwargs):
        return client.post(path,base_url='https://localhost',**kwargs)

    def sign_in(self,client,password='test-only-workspace-password'):
        page = self.get(client,'/login').get_data(as_text=True)
        token = re.search(r'name="csrf_token" value="([^"]+)"',page).group(1)
        return self.post(client,'/login',data={'csrf_token':token,'password':password})

    def test_anonymous_visitors_cannot_read_owner_data_or_spend_api_credit(self):
        visitor = self.app.test_client()
        self.assertIn('Public practice demo',self.get(visitor,'/').get_data(as_text=True))
        self.assertFalse(self.get(visitor,'/api/config').get_json()['live_ready'])
        self.assertNotEqual(self.get(visitor,'/api/profile').get_json()['profile']['display_name'],'Private owner profile')
        self.assertEqual(self.get(visitor,'/api/contacts').get_json()['contacts'],[])
        with patch('services.search.search_public_profiles') as provider:
            self.assertEqual(self.post(visitor,'/api/discover',json=self.filters).status_code,401)
            provider.assert_not_called()
        self.assertEqual(self.post(visitor,'/api/contacts',json=self.live).status_code,401)

    def test_practice_edits_and_contacts_are_isolated_between_browsers(self):
        first, second = self.app.test_client(), self.app.test_client()
        profile = self.get(first,'/api/profile').get_json()['profile']
        edited = first.put('/api/profile',base_url='https://localhost',json=dict(profile,display_name='First browser only'))
        self.assertEqual(edited.status_code,200)
        sample = dict(self.live,title='Fictional practice contact',url='https://example.com/people/practice-test',mode='demo')
        contact_id = self.post(first,'/api/contacts',json=sample).get_json()['contact']['id']
        self.assertEqual(len(self.get(first,'/api/contacts').get_json()['contacts']),1)
        self.assertEqual(self.get(second,'/api/contacts').get_json()['contacts'],[])
        self.assertNotEqual(self.get(second,'/api/profile').get_json()['profile']['display_name'],'First browser only')
        attempted = second.patch(f'/api/contacts/{contact_id}',base_url='https://localhost',json={'notes':'Other browser'})
        self.assertEqual(attempted.status_code,404)
        self.assertEqual(load_profile(self.config['PROFILE_PATH'])[0]['display_name'],'Private owner profile')

    def test_login_logout_and_csrf_preserve_private_boundary(self):
        client = self.app.test_client()
        missing_token = self.post(client,'/login',data={'password':'test-only-workspace-password'})
        self.assertEqual(missing_token.status_code,400)
        self.assertEqual(self.sign_in(client,password='incorrect').status_code,401)
        signed_in = self.sign_in(client)
        self.assertEqual(signed_in.status_code,302)
        cookie = signed_in.headers['Set-Cookie']
        for flag in ['Secure','HttpOnly','SameSite=Lax']:
            self.assertIn(flag,cookie)
        self.assertTrue(self.get(client,'/api/config').get_json()['live_ready'])
        self.assertEqual(self.get(client,'/api/profile').get_json()['profile']['display_name'],'Private owner profile')
        self.assertEqual(self.get(client,'/api/contacts').get_json()['contacts'][0]['notes'],'Private owner notes')
        self.assertEqual(self.post(client,'/logout').status_code,302)
        self.assertFalse(self.get(client,'/api/config').get_json()['live_ready'])
        self.assertEqual(self.get(client,'/api/contacts').get_json()['contacts'],[])

    def test_owner_live_requests_are_capped_across_app_instances(self):
        client = self.app.test_client()
        self.sign_in(client)
        with patch('services.search.search_public_profiles',return_value={'profiles':[],'generated_count':0}) as provider:
            for _ in range(2):
                self.assertEqual(self.post(client,'/api/discover',json=self.filters).status_code,200)
            self.assertEqual(self.post(client,'/api/discover',json=self.filters).status_code,429)
            other = create_app(self.config).test_client()
            self.sign_in(other)
            self.assertEqual(self.post(other,'/api/discover',json=self.filters).status_code,429)
            self.assertEqual(provider.call_count,2)

    def test_hosting_rejects_foreign_origins_and_does_not_cache_personal_responses(self):
        client = self.app.test_client()
        response = self.post(client,'/api/discover',json=dict(self.filters,mode='demo'),headers={'Origin':'https://elsewhere.invalid'})
        self.assertEqual(response.status_code,403)
        for path in ['/','/api/profile','/api/contacts','/login']:
            response = self.get(client,path)
            self.assertEqual(response.headers['Cache-Control'],'no-store')
            self.assertIn("frame-ancestors 'none'",response.headers['Content-Security-Policy'])
        self.assertEqual(self.get(client,'/healthz').status_code,200)

    def test_hosted_mode_fails_closed_without_a_session_secret(self):
        with self.assertRaises(RuntimeError):
            create_app(dict(self.config,SECRET_KEY=None))

    def test_private_environment_seed_never_appears_in_public_practice(self):
        initial, _ = load_profile(self.config['PROFILE_PATH'])
        initial['display_name'] = 'Environment-seeded owner'
        settings = dict(self.config,PROFILE_PATH=self.root/'seeded-profile.json')
        with patch.dict(os.environ,{'BOOTSTRAP_PROFILE_JSON':json.dumps(initial)}):
            app = create_app(settings)
            visitor = app.test_client()
            self.assertNotEqual(self.get(visitor,'/api/profile').get_json()['profile']['display_name'],initial['display_name'])
            self.sign_in(visitor)
            self.assertEqual(self.get(visitor,'/api/profile').get_json()['profile']['display_name'],initial['display_name'])
            visitor.put('/api/profile',base_url='https://localhost',json=dict(initial,display_name='Newer saved profile'))
            create_app(settings)
            self.assertEqual(load_profile(settings['PROFILE_PATH'])[0]['display_name'],'Newer saved profile')


if __name__ == '__main__':
    unittest.main()
