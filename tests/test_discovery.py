import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from app import create_app
from services.matching import build_query, canonical_profile_url, rank_profiles
from services.search import sourced_profiles
from services.profile import load_profile, save_profile


def profile(slug, description):
    return {"title": f"{slug} — Finance professional", "url": f"https://www.linkedin.com/in/{slug}", "description": description}


def search_report(profiles, suggested=None):
    return {"profiles": profiles, "generated_count": len(profiles) if suggested is None else suggested}


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.profile_path = Path(self.directory.name) / "profile.json"

    def test_education_is_not_confused_with_employment(self):
        employee = profile("employee", "Finance. Works at Carnegie Mellon University in Dallas.")
        alumnus = profile("alumnus", "Finance. Education: Carnegie Mellon University. Dallas was a previous location.")
        ranked = rank_profiles([employee, alumnus], "finance", "dallas")
        self.assertTrue(ranked[0]["education_mentioned"])
        self.assertFalse(ranked[1]["education_mentioned"])
        self.assertTrue(any("unconfirmed" in reason for reason in ranked[1]["reasons"]))
        self.assertTrue(any("confirm their current location" in reason for reason in ranked[0]["reasons"]))

    def test_profile_urls_are_filtered_and_deduplicated(self):
        valid = profile("valid", "Finance at a company.")
        duplicate = dict(valid, url=valid["url"] + "/?utm_source=test")
        invalid = [dict(valid, url=url) for url in [
            "javascript:alert(1)", "https://linkedin.com.attacker.test/in/person",
            "https://www.linkedin.com/jobs/view/123", "https://user:secret@linkedin.com/in/person",
            "https://example.com/people/example",
        ]]
        self.assertEqual(len(rank_profiles([valid, duplicate, *invalid], "finance", "dallas")), 1)
        self.assertIsNone(canonical_profile_url("https://example.com/people/example"))
        self.assertIsNotNone(canonical_profile_url("https://example.com/people/example", demo=True))

    def test_remote_exploration_does_not_claim_remote_jobs(self):
        query = build_query("finance", "remote")
        self.assertNotIn("remote", query.lower())
        ranked = rank_profiles([profile("person", "Finance. Education: Carnegie Mellon University.")], "finance", "remote")
        self.assertFalse(ranked[0]["location_mentioned"])
        self.assertTrue(any("availability is unknown" in reason for reason in ranked[0]["reasons"]))
        self.assertEqual(rank_profiles([profile("person", "A teacher with no career match.")], "sales", "dallas"), [])

    def test_generated_urls_require_search_source_support(self):
        found = profile("found", "Finance.")
        invented = profile("invented", "Finance.")
        items = [{"type": "web_search_call", "action": {"sources": [{"type": "url", "url": found["url"] + "/"}]}}]
        self.assertEqual(sourced_profiles(json.dumps({"profiles": [found, invented]}), items), search_report([found], suggested=2))
        self.assertEqual(sourced_profiles(json.dumps({"profiles": [found]}), []), search_report([], suggested=1))

    def test_api_handles_bad_inputs_and_keeps_modes_separate(self):
        client = create_app({"TESTING": True, "OPENAI_API_KEY": "", "PROFILE_PATH": self.profile_path}).test_client()
        config = client.get("/api/config").get_json()
        self.assertFalse(config["live_ready"])
        self.assertNotIn("OPENAI_API_KEY", config)
        filters = {"career": "finance", "location": "dallas", "mode": "live"}
        missing = client.post("/api/discover", json=filters)
        self.assertEqual(missing.status_code, 503)
        self.assertNotIn("profiles", missing.get_json())
        for invalid in [[], dict(filters, career=[]), dict(filters, location="unknown"), dict(filters, mode="guess")]:
            with self.subTest(invalid=invalid):
                self.assertEqual(client.post("/api/discover", json=invalid).status_code, 400)
        self.assertEqual(client.post("/api/discover", data="not-json", content_type="application/json").status_code, 400)
        with patch("services.search.search_public_profiles") as provider:
            demo = client.post("/api/discover", json=dict(filters, mode="demo")).get_json()
            provider.assert_not_called()
        self.assertEqual(demo["mode"], "demo")
        self.assertIsNone(demo["query"])
        self.assertGreater(len(demo["profiles"]), 0)
        self.assertTrue(all("Fictional example" in item["summary"] for item in demo["profiles"]))
        with patch("services.search.search_public_profiles", return_value=search_report([profile("live", "Finance. Dallas.")])):
            live = client.post("/api/discover", json=filters).get_json()
        self.assertEqual(live["mode"], "live")
        self.assertEqual(len(live["profiles"]), 1)
        self.assertIn("AI-assisted", live["notice"])

    def test_keyword_focus_replaces_school_requirement_and_uses_aliases(self):
        query = build_query("finance", "dallas", keywords="Example Capital")
        self.assertIn('"Example Capital"', query)
        self.assertNotIn("Carnegie Mellon", query)
        relevant = profile("relevant", "Works at Example Capital in private equity. Dallas.")
        unrelated = profile("unrelated", "Finance. Education: Carnegie Mellon University. Dallas.")
        ranked = rank_profiles([unrelated, relevant], "finance", "dallas", keywords="Example Capital")
        self.assertEqual([item["url"] for item in ranked], [relevant["url"]])
        self.assertFalse(ranked[0]["education_mentioned"])
        athlete = profile("athlete", "Former college football player now working in finance.")
        ranked = rank_profiles([athlete], "finance", "remote", keywords="student athlete", background_keywords=["student athlete", "Python"])
        self.assertEqual(ranked[0]["background_overlaps"], ["student athlete"])
        self.assertTrue(any("Your search focus" in reason for reason in ranked[0]["reasons"]))
        self.assertIn('"Financial Analyst Student Training"', build_query("finance", "remote", keywords="FAST"))
        self.assertEqual(rank_profiles([profile("fast-worker", "A fast worker in finance.")], "finance", "remote", keywords="FAST"), [])

    def test_professional_profile_persists_and_preserves_existing_data_on_errors(self):
        initial, configured = load_profile(self.profile_path)
        self.assertFalse(configured)
        personal = dict(initial, display_name="Test student", experience="Example Capital — Incoming Winter Intern", keywords=["student athlete", "Python"])
        saved = save_profile(self.profile_path, personal)
        restored, configured = load_profile(self.profile_path)
        self.assertTrue(configured)
        self.assertEqual(restored, saved)
        with self.assertRaises(ValueError):
            save_profile(self.profile_path, dict(personal, keywords=[{}]))
        self.assertEqual(load_profile(self.profile_path)[0], saved)

    def test_profile_controls_context_and_bad_keywords_never_call_provider(self):
        client = create_app({"TESTING": True, "OPENAI_API_KEY": "", "PROFILE_PATH": self.profile_path}).test_client()
        data = client.get("/api/profile").get_json()
        self.assertFalse(data["configured"])
        personal = dict(data["profile"], display_name="Test student", keywords=["student athlete", "Python"])
        self.assertEqual(client.put("/api/profile", json=personal).status_code, 200)
        self.assertEqual(client.get("/api/profile").get_json()["profile"], personal)
        filters = {"career":"finance", "location":"dallas", "mode":"live", "keywords":"Example Capital", "use_profile":True}
        candidate = profile("candidate", "Finance at Example Capital. Education: Carnegie Mellon University. Dallas.")
        with patch("services.search.search_public_profiles", return_value=search_report([candidate])) as provider:
            response = client.post("/api/discover", json=filters)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(provider.call_args.args), 3)
            self.assertEqual(provider.call_args.kwargs, {})
            self.assertNotIn(personal["display_name"], provider.call_args.args[0])
            self.assertNotIn(personal["experience"], provider.call_args.args[0])
            self.assertNotIn("Carnegie Mellon", provider.call_args.args[0])
        with patch("services.search.search_public_profiles", return_value=search_report([candidate])) as provider:
            client.post("/api/discover", json=dict(filters, use_profile=False))
            self.assertEqual(provider.call_args.kwargs, {})
            self.assertEqual(len(provider.call_args.args), 3)
        with patch("services.search.search_public_profiles") as provider:
            for bad in [None, [], "x" * 121, "site:unrelated.test"]:
                with self.subTest(keyword=bad):
                    self.assertEqual(client.post("/api/discover", json=dict(filters, keywords=bad)).status_code, 400)
            provider.assert_not_called()
        self.profile_path.write_text("corrupt local profile")
        self.assertEqual(client.put("/api/profile", json=personal).status_code, 400)
        self.assertEqual(self.profile_path.read_text(), "corrupt local profile")

    def test_analytics_city_query_has_no_hidden_school_restriction(self):
        personal, _ = load_profile(self.profile_path)
        save_profile(self.profile_path, dict(personal, school="Carnegie Mellon University"))
        client = create_app({"TESTING": True, "PROFILE_PATH": self.profile_path}).test_client()
        candidate = {"title": "Test Person — Business Intelligence", "url": "https://www.linkedin.com/in/analytics-test", "description": "Business intelligence in Dallas. Education: Carnegie Mellon University."}
        filters = {"career":"analytics", "location":"dallas", "mode":"live", "keywords":""}
        with patch("services.search.search_public_profiles", return_value=search_report([candidate])) as provider:
            personalized = client.post('/api/discover', json=dict(filters, use_profile=True)).get_json()
            plain = client.post('/api/discover', json=dict(filters, use_profile=False)).get_json()
        query = personalized["query"]
        self.assertEqual(query, plain["query"])
        self.assertIn('"Dallas"', query)
        for title in ['business analyst', 'business analytics', 'data analyst', 'business intelligence']:
            self.assertIn(f'"{title}"', query)
        self.assertNotIn('Carnegie Mellon', query)
        self.assertEqual(len(personalized["profiles"]), 1)
        self.assertTrue(personalized["profiles"][0]["education_mentioned"])
        self.assertFalse(plain["profiles"][0]["education_mentioned"])
        self.assertGreater(personalized["profiles"][0]["score"], plain["profiles"][0]["score"])
        self.assertIn('All schools', personalized["scope"])
        self.assertEqual(provider.call_count, 2)  # One paid request per explicit search.

    def test_empty_results_explain_search_source_and_matching_stages(self):
        client = create_app({"TESTING": True, "PROFILE_PATH": self.profile_path}).test_client()
        filters = {"career":"analytics", "location":"dallas", "mode":"live", "keywords":""}
        unrelated = {"title":"Test Person — Teacher", "url":"https://www.linkedin.com/in/teacher-test", "description":"Teaches art in Dallas."}
        cases = [
            (search_report([]), 'no_suggestions', 0),
            (search_report([], suggested=3), 'unconfirmed_sources', 0),
            (search_report([unrelated]), 'no_matching_summaries', 1),
        ]
        for report, expected_reason, supported in cases:
            with self.subTest(reason=expected_reason):
                with patch('services.search.search_public_profiles', return_value=report) as provider:
                    response = client.post('/api/discover', json=filters)
                self.assertEqual(response.status_code, 200)
                data = response.get_json()
                self.assertEqual(data['profiles'], [])
                self.assertEqual(data['empty_reason'], expected_reason)
                self.assertTrue(data['empty_message'])
                self.assertEqual(data['search_stats']['source_supported'], supported)
                self.assertEqual(data['search_stats']['suggested'], report['generated_count'])
                provider.assert_called_once()

    def test_cmu_filter_requires_education_rather_than_employment_or_uncertainty(self):
        descriptions = {
            'alumnus': 'Finance. Education: Carnegie Mellon University. Dallas.',
            'tepper': 'Finance. Tepper School of Business graduate. Dallas.',
            'employee': 'Finance. Works at Carnegie Mellon University in Dallas.',
            'other-school': 'Finance. Education: University of Texas at Dallas.',
            'negated': 'Finance. Not a Carnegie Mellon University alumnus. Dallas.',
            'unverified': 'Finance. Education: Carnegie Mellon University unverified. Dallas.',
        }
        results = [profile(slug, description) for slug, description in descriptions.items()]
        broad = rank_profiles(results, 'finance', 'dallas', school='')
        self.assertEqual(len(broad), len(results))
        focused = rank_profiles(results, 'finance', 'dallas', school='', cmu_only=True)
        self.assertEqual({item['url'] for item in focused}, {profile(slug, '')['url'] for slug in ['alumnus','tepper']})
        self.assertTrue(all(item['cmu_education_mentioned'] for item in focused))
        self.assertTrue(all(not item['education_mentioned'] for item in focused))  # Profile ranking was disabled.
        self.assertTrue(all(any('verify it' in reason for reason in item['reasons']) for item in focused))

    def test_cmu_filter_is_explicit_combines_with_keywords_and_validates_input(self):
        client = create_app({'TESTING':True, 'PROFILE_PATH':self.profile_path}).test_client()
        filters = {'career':'finance','location':'dallas','mode':'live','keywords':'Example Capital','use_profile':False,'cmu_only':True}
        alumnus = profile('alumnus', 'Finance at Example Capital. Education: Carnegie Mellon University. Dallas.')
        employee = profile('employee', 'Finance at Example Capital. Works at Carnegie Mellon University. Dallas.')
        unrelated = profile('unrelated', 'Finance at Another Capital. Carnegie Mellon University graduate. Dallas.')
        with patch('services.search.search_public_profiles', return_value=search_report([alumnus,employee,unrelated])) as provider:
            data = client.post('/api/discover', json=filters).get_json()
        self.assertEqual([item['url'] for item in data['profiles']], [alumnus['url']])
        self.assertIn('"Carnegie Mellon"', provider.call_args.args[0])
        self.assertIn('"Example Capital"', provider.call_args.args[0])
        self.assertTrue(data['cmu_only'])
        self.assertIn('CMU education only', data['scope'])
        self.assertIn('Keyword: Example Capital', data['scope'])
        self.assertNotIn('All schools', data['scope'])
        with patch('services.search.search_public_profiles', return_value=search_report([employee])):
            empty = client.post('/api/discover', json=filters).get_json()
        self.assertEqual(empty['profiles'], [])
        self.assertIn('all your selected filters', empty['empty_message'])
        self.assertIn('Turn it off', empty['empty_message'])
        with patch('services.search.search_public_profiles') as provider:
            for bad in [None, 'true', 1, []]:
                with self.subTest(cmu_only=bad):
                    self.assertEqual(client.post('/api/discover', json=dict(filters,cmu_only=bad)).status_code,400)
            provider.assert_not_called()

    def test_multiple_areas_match_any_selected_area_without_duplicate_profiles(self):
        results = [
            {'title':'Test Finance Person','url':'https://www.linkedin.com/in/test-finance','description':'Investment banking in Dallas.'},
            {'title':'Test Consulting Person','url':'https://www.linkedin.com/in/test-consulting','description':'Strategy consultant in Dallas.'},
            {'title':'Test Both Person','url':'https://www.linkedin.com/in/test-both','description':'Finance consultant in Dallas.'},
            {'title':'Test Sales Person','url':'https://www.linkedin.com/in/test-sales','description':'Account executive in Dallas.'},
        ]
        ranked = rank_profiles([*results, results[2]], ['finance','consulting'], 'dallas', school='')
        self.assertEqual({item['url'] for item in ranked}, {item['url'] for item in results[:3]})
        both = next(item for item in ranked if item['url'] == results[2]['url'])
        self.assertEqual(both['matched_careers'], ['Finance','Consulting'])
        self.assertTrue(any('Finance, Consulting' in reason for reason in both['reasons']))
        self.assertEqual(len(ranked), 3)

    def test_multiple_areas_use_one_search_and_keep_keyword_and_cmu_requirements(self):
        client = create_app({'TESTING':True,'PROFILE_PATH':self.profile_path}).test_client()
        candidate = {'title':'Test Consulting Person','url':'https://www.linkedin.com/in/multiple-area-test','description':'Consultant at Example Capital in Dallas. Education: Carnegie Mellon University.'}
        employee = dict(candidate,url='https://www.linkedin.com/in/multiple-area-employee',description='Consultant at Example Capital in Dallas. Works at Carnegie Mellon University.')
        wrong_keyword = dict(candidate,url='https://www.linkedin.com/in/multiple-area-other',description='Finance at Another Capital. Education: Carnegie Mellon University.')
        filters = {'careers':['consulting','finance','finance'],'location':'dallas','mode':'live','keywords':'Example Capital','cmu_only':True,'use_profile':False}
        with patch('services.search.search_public_profiles',return_value=search_report([candidate,employee,wrong_keyword])) as provider:
            for invalid in [[], 'finance', ['unknown'], [{}], ['finance',None], ['finance']*6]:
                with self.subTest(careers=invalid):
                    self.assertEqual(client.post('/api/discover',json=dict(filters,careers=invalid)).status_code,400)
            provider.assert_not_called()
            response = client.post('/api/discover',json=filters)
            provider.assert_called_once()
        self.assertEqual(response.status_code,200)
        data = response.get_json()
        self.assertEqual(data['careers'],['finance','consulting'])
        self.assertEqual([item['url'] for item in data['profiles']],[candidate['url']])
        query = provider.call_args.args[0]
        self.assertIn('(finance OR consultant)',query)
        self.assertIn('"Carnegie Mellon"',query)
        self.assertIn('"Example Capital"',query)
        self.assertIn('Finance, Consulting',data['scope'])


if __name__ == "__main__":
    unittest.main()
