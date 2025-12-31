import unittest
from app.services.analysis_service import AnalysisService

class TestAnalysisService(unittest.TestCase):
    def test_high_risk_keywords(self):
        video = {
            "title": "Amazing Spiderman Full Movie",
            "channel_title": "RandomUser",
            "video_id": "123"
        }
        result = AnalysisService.analyze_video(video)
        # "full movie" is a keyword
        self.assertGreater(result["risk_score"], 0)
        risk_str = str(result["risk_factors"]).lower()
        self.assertTrue("full movie" in risk_str)

    def test_vevo_heuristic(self):
        video = {
            "title": "New Song",
            "channel_title": "TaylorSwiftVEVO",
            "video_id": "456"
        }
        result = AnalysisService.analyze_video(video)
        self.assertGreater(result["risk_score"], 30)
        self.assertIn("Channel appears to be VEVO (Official)", result["risk_factors"])
        
    def test_low_risk(self):
        video = {
            "title": "My cat playing piano",
            "channel_title": "CatLover",
            "video_id": "789"
        }
        result = AnalysisService.analyze_video(video)
        self.assertEqual(result["risk_score"], 0)
        self.assertEqual(result["status"], "Low Risk")

if __name__ == '__main__':
    unittest.main()
