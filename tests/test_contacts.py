from datetime import date
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from app import create_app
from services.contacts import list_contacts, next_step, save_contact, update_contact


def result(mode="live"):
    return {"title":"Test Person — Finance", "url":"https://www.linkedin.com/in/test-contact-901",
            "summary":"Fictional test record. Finance and football.", "reasons":["Test reason"], "mode":mode}


class ContactTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.database = Path(self.directory.name) / "contacts.sqlite3"
        self.config = {"TESTING":True, "OPENAI_API_KEY":"", "CONTACTS_PATH":self.database,
                       "PROFILE_PATH":Path(self.directory.name) / "profile.json"}

    def test_save_is_unique_and_preserves_progress_on_resave(self):
        contact, created = save_contact(self.database, result())
        self.assertTrue(created)
        update_contact(self.database, contact["id"], {"status":"contacted", "notes":"Keep my notes", "last_contacted_on":"2026-11-17", "next_step_on":"2026-12-05"})
        duplicate = dict(result(), url=result()["url"] + "/?tracking=1", summary="Different search summary")
        saved, created = save_contact(self.database, duplicate)
        self.assertFalse(created)
        self.assertEqual(saved["notes"], "Keep my notes")
        self.assertEqual(saved["status"], "contacted")
        self.assertEqual(saved["next_step_on"], "2026-12-05")
        self.assertEqual(saved["summary"], result()["summary"])
        self.assertEqual(len(list_contacts(self.database)), 1)

    def test_due_dates_and_follow_up_guidance_have_calendar_boundaries(self):
        contact, _ = save_contact(self.database, result())
        contacted = {**contact,"status":"contacted","last_contacted_on":"2026-11-17"}
        today = date(2026,12,1)
        step = next_step(contacted,today=today)
        self.assertEqual(step["date"], "2026-12-01")
        self.assertEqual(step["timing"], "today")
        self.assertTrue(step["date_is_suggested"])
        self.assertEqual(next_step(contacted,today=date(2026,12,2))["timing"], "overdue")
        chosen = {**contacted,"next_step_on":"2026-12-05"}
        self.assertEqual(next_step(chosen,today=today)["timing"], "upcoming")
        self.assertFalse(next_step(chosen,today=today)["date_is_suggested"])
        paused = next_step({**chosen,"status":"paused"},today=date(2027,1,1))
        self.assertEqual(paused["timing"], "paused")
        self.assertIsNone(paused["date"])
        self.assertIsNone(next_step({**contacted,"status":"followed_up"},today=today)["date"])
        scheduled = next_step({**chosen,"status":"scheduled"},today=date(2026,12,6))
        self.assertIn("Update how", scheduled["title"])

    def test_invalid_edits_do_not_destroy_saved_notes(self):
        contact, _ = save_contact(self.database, result())
        update_contact(self.database,contact["id"],{"notes":"Original notes"})
        for edit in [{"status":"unknown"},{"notes":"x"*5001},{"next_step_on":"2026-02-30"},{"next_step_on":"20261201"},{"url":"https://example.com"}]:
            with self.subTest(edit=list(edit)):
                with self.assertRaises(ValueError):
                    update_contact(self.database,contact["id"],edit)
        self.assertEqual(list_contacts(self.database)[0]["notes"], "Original notes")

    def test_practice_contacts_cannot_masquerade_as_live_profiles(self):
        with self.assertRaises(ValueError):
            save_contact(self.database,result(mode="demo"))
        practice = dict(result(mode="demo"),url="https://example.com/people/test-example")
        with self.assertRaises(ValueError):
            save_contact(self.database,dict(practice,mode="live"))
        save_contact(self.database,practice)
        save_contact(self.database,result())
        self.assertEqual(sorted(item["mode"] for item in list_contacts(self.database)), ["demo","live"])

    def test_api_persists_across_app_instances_without_search_calls(self):
        client = create_app(self.config).test_client()
        with patch("services.search.search_public_profiles") as provider:
            added = client.post('/api/contacts',json=result())
            self.assertEqual(added.status_code,201)
            contact_id = added.get_json()["contact"]["id"]
            notes = "<script>not executable</script> '; DROP TABLE contacts; --"
            edited = client.patch(f'/api/contacts/{contact_id}',json={"notes":notes,"status":"replied"})
            self.assertEqual(edited.status_code,200)
            reopened = create_app(self.config).test_client().get('/api/contacts').get_json()
            self.assertEqual(reopened["contacts"][0]["notes"],notes)
            self.assertEqual(reopened["contacts"][0]["status"],"replied")
            self.assertIn("next_step",reopened["contacts"][0])
            self.assertEqual(client.post('/api/contacts',json=result()).status_code,200)
            self.assertEqual(client.patch('/api/contacts/999',json={"notes":"Nothing"}).status_code,404)
            self.assertEqual(client.post('/api/contacts',json=[]).status_code,400)
            provider.assert_not_called()

    def test_unreadable_database_is_reported_without_resetting_it(self):
        self.database.write_text('not a sqlite database')
        response = create_app(self.config).test_client().get('/api/contacts')
        self.assertEqual(response.status_code,503)
        self.assertIn('not been reset',response.get_json()["error"])
        self.assertEqual(self.database.read_text(),'not a sqlite database')


if __name__ == '__main__':
    unittest.main()
