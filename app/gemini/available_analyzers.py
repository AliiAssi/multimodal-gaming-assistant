from app.analysis.chess  import ChessAnalyzer
from app.analysis.sports import SportsAnalyzer

AVAILABLE_ANALYZERS = [
    ChessAnalyzer,
    SportsAnalyzer,
    None  
]