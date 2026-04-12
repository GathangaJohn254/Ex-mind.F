"""
Crisis level constants
"""
class CrisisLevel:
    """Crisis level constants"""
    
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    
    LEVEL_SCORES = {
        LOW: 1,
        MEDIUM: 2,
        HIGH: 3,
        CRITICAL: 4
    }
    
    LEVEL_DISPLAY = {
        LOW: "Low Risk",
        MEDIUM: "Medium Risk",
        HIGH: "High Risk",
        CRITICAL: "Critical Risk"
    }
    
    ESCALATION_THRESHOLDS = {
        'volunteer': 40,  # Score >= 40 escalates to volunteer
        'emergency': 80   # Score >= 80 escalates to emergency
    }
    
    @classmethod
    def get_level(cls, score):
        """Get crisis level from score"""
        if score >= 80:
            return cls.CRITICAL
        elif score >= 60:
            return cls.HIGH
        elif score >= 40:
            return cls.MEDIUM
        else:
            return cls.LOW