from typing import Dict, Any, List

class AnalysisService:
    RISK_KEYWORDS = ["copyright", "official video", "music video", "lyrics", "cover", "full movie"]
    
    @staticmethod
    def analyze_video(video_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyzes a single video for potential copyright infringement risks based on metadata.
        """
        title = video_data.get("title", "").lower()
        channel = video_data.get("channel_title", "").lower()
        
        risk_score = 0
        risk_factors = []
        
        # Check title keywords
        for keyword in AnalysisService.RISK_KEYWORDS:
            if keyword in title:
                risk_score += 15
                risk_factors.append(f"Title contains '{keyword}'")
                
        # Heuristic: VEVO channels are usually official rights holders
        if "vevo" in channel:
             risk_score += 40
             risk_factors.append("Channel appears to be VEVO (Official)")
             
        # Normalize score
        risk_score = min(risk_score, 100)
        
        return {
            **video_data,
            "risk_score": risk_score,
            "risk_factors": risk_factors,
            "status": "High Risk" if risk_score >= 50 else ("Medium Risk" if risk_score > 20 else "Low Risk")
        }

    @staticmethod
    def analyze_batch(videos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Analyzes a list of videos.
        """
        return [AnalysisService.analyze_video(v) for v in videos]
